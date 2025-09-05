import asyncio
import logging
from io import BytesIO
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.config import Config
from app.core.photo_analyzer import PhotoAnalyzer
from app.core.advice_renderer import AdviceRenderer
from app.core.session import SessionStore
from app.utils.file_utils import FileUtils

# Настройка логирования
log_level = getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO)
logging.basicConfig(level=log_level)
logger = logging.getLogger(__name__)


class PhotoAdviceBot:
    """Telegram бот для анализа фотографий и предоставления советов"""
    
    def __init__(self):
        # Инициализация компонентов
        self.bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
        self.dp = Dispatcher()
        self.session_store = SessionStore()
        self.analyzer = PhotoAnalyzer()
        self.renderer = AdviceRenderer()
        
        # Регистрация обработчиков
        self._register_handlers()
    
    def _register_handlers(self):
        """Регистрирует все обработчики команд и сообщений"""
        
        # Команды
        self.dp.message.register(self.cmd_start, Command("start"))
        self.dp.message.register(self.cmd_help, Command("help"))
        self.dp.message.register(self.cmd_reset, Command("reset"))
        
        # Обработка фото
        self.dp.message.register(self.handle_photo, F.photo)
        
        # Обработка текста
        self.dp.message.register(self.handle_text, F.text)
        
        # Обработка callback запросов
        self.dp.callback_query.register(self.handle_callback)
    
    async def cmd_start(self, message: types.Message):
        """Обработчик команды /start"""
        welcome_text = """
📸 **Добро пожаловать в Photo Advice Bot!**

Я анализирую ваши фотографии и даю советы вместе с **мудростью великих мастеров** — фотографов, художников, режиссеров и операторов!

**📷 Что я делаю:**
• Анализирую композицию, освещение, технику
• Подбираю **цитаты известных мастеров**, подходящие к вашему фото
• Даю персональные советы по улучшению

**🎭 Мастера, чьи слова вы услышите:**
• Анри Картье-Брессон, Ансель Адамс
• Стэнли Кубрик, Роджер Дикинс  
• Леонардо да Винчи, Пикассо
• И многие другие...

**🔍 Команды:**
/help - помощь
/reset - начать заново
        """
        
        await message.answer(welcome_text)
    
    async def cmd_help(self, message: types.Message):
        """Обработчик команды /help"""
        help_text = """
🆘 **Помощь по использованию бота**

**📸 Анализ фото:**
• Отправьте любое фото
• Бот проанализирует композицию, освещение, технику
• Получите конкретные советы по улучшению

**🎯 Типы советов:**
• Композиция (правило третей, симметрия, линии)
• Освещение (контраст, тени, цветовая температура)
• Техника (резкость, глубина резкости, экспозиция)
• Постобработка (цветокоррекция, контраст, насыщенность)

**💡 Дополнительные функции:**
• Анализ настроения фото
• Рекомендации по стилю
• Советы по улучшению
        """
        
        await message.answer(help_text)
    
    async def cmd_reset(self, message: types.Message):
        """Обработчик команды /reset"""
        session = self.session_store.get_session(message.from_user.id)
        session.reset_photo_state()
        
        await message.answer("✅ Готово! Отправьте новое фото для анализа.")
    
    async def handle_photo(self, message: types.Message):
        """Обработчик фото"""
        try:
            # Получаем фото с наилучшим качеством
            photo = message.photo[-1]
            
            # Скачиваем фото
            file_info = await self.bot.get_file(photo.file_id)
            file_url = f"https://api.telegram.org/file/bot{Config.TELEGRAM_BOT_TOKEN}/{file_info.file_path}"
            
            # Скачиваем данные фото
            image_data = await FileUtils.download_image(file_url)
            if not image_data:
                await message.answer("❌ Ошибка загрузки фото. Попробуйте еще раз.")
                return
            
            # Проверяем размер фото
            if FileUtils.is_image_too_large(image_data):
                await message.answer("❌ Фото слишком большое. Максимальный размер: 20 МБ.")
                return
            
            # Изменяем размер если нужно
            image_data = FileUtils.resize_image_if_needed(image_data)
            
            # Анализируем фото
            status_message = await message.answer("🔍 Анализирую фото...")
            
            try:
                analysis_result = await self.analyzer.analyze_photo(image_data)
                
                if not analysis_result:
                    await status_message.edit_text("❌ Не удалось проанализировать фото. Попробуйте другое фото или проверьте качество изображения.")
                    return
                    
                # Удаляем сообщение о статусе
                await status_message.delete()
                
            except Exception as e:
                logger.error(f"Ошибка анализа фото: {e}")
                await status_message.edit_text("❌ Произошла ошибка при анализе фото. Попробуйте еще раз.")
                return
            
            # Получаем вдохновляющую цитату
            quote = await self.analyzer.get_inspirational_quote(analysis_result)
            
            # Формируем текстовый ответ
            advice_text = self._format_advice_text(analysis_result, quote)
            
            # Создаем карточку с советами (передаем оригинальное фото)
            card_data = self.renderer.render_advice_card(analysis_result, quote, image_data)
            
            # Отправляем результат
            await message.answer_photo(
                photo=BufferedInputFile(card_data, filename="photo_advice.png"),
                caption=advice_text
            )
            
            # Создаем клавиатуру с дополнительными действиями
            keyboard = InlineKeyboardBuilder()
            keyboard.add(InlineKeyboardButton(
                text="📊 Детальные оценки",
                callback_data="detailed_scores"
            ))
            keyboard.add(InlineKeyboardButton(
                text="🔧 Конкретные проблемы", 
                callback_data="specific_issues"
            ))
            keyboard.add(InlineKeyboardButton(
                text="📐 Композиция",
                callback_data="composition_help"
            ))
            keyboard.add(InlineKeyboardButton(
                text="🎭 Другая цитата",
                callback_data="more_quotes"
            ))
            keyboard.add(InlineKeyboardButton(
                text="📷 Техника",
                callback_data="technical_advice"
            ))
            keyboard.add(InlineKeyboardButton(
                text="🔄 Новый анализ",
                callback_data="new_analysis"
            ))
            
            keyboard.adjust(2)
            
            await message.answer(
                "🎉 Анализ завершен! Что хотите узнать еще?",
                reply_markup=keyboard.as_markup()
            )
            
            # Сохраняем в сессию
            session = self.session_store.get_session(message.from_user.id)
            session.current_photo_analysis = analysis_result
            session.add_advice_shown(analysis_result.main_advice)
        
        except Exception as e:
            logger.error(f"Ошибка обработки фото: {e}")
            await message.answer("❌ Ошибка анализа фото. Попробуйте еще раз.")
    
    async def handle_text(self, message: types.Message):
        """Обработчик текстовых сообщений"""
        text = message.text.strip().lower()
        
        if text in ['совет', 'советы', 'помощь', 'help']:
            await self.cmd_help(message)
        elif text in ['сброс', 'reset', 'новый', 'заново']:
            await self.cmd_reset(message)
        else:
            await message.answer(
                "📸 Отправьте фото для анализа или используйте команды:\n"
                "/help - помощь\n"
                "/reset - начать заново"
            )
    
    def _format_advice_text(self, analysis_result, quote=None) -> str:
        """Форматирует краткий текст с основным советом"""
        # Описание фото
        text = f"📸 **{analysis_result.photo_description}**\n\n"
        
        # Главный совет
        text += f"💡 **{analysis_result.main_advice}**\n\n"
        
        # Общая оценка
        text += f"⭐ **Оценка: {analysis_result.overall_score}/10**\n\n"
        
        # Цитата мастера (сокращенная)
        if quote:
            text += f"🎭 *«{quote['text'][:100]}{'...' if len(quote['text']) > 100 else ''}»*\n"
            text += f"— **{quote['author']}**\n\n"
        
        text += "👇 **Используйте кнопки для подробностей**"
        
        return text
    
    async def handle_callback(self, callback: types.CallbackQuery):
        """Обработчик callback запросов"""
        await callback.answer()
        
        data = callback.data
        session = self.session_store.get_session(callback.from_user.id)
        
        if data == "more_quotes":
            # Дополнительные цитаты
            if not session.current_photo_analysis:
                await callback.message.answer("❌ Сначала проанализируйте фото.")
                return
            
            try:
                quotes = await self.analyzer.get_multiple_quotes(session.current_photo_analysis, 2)
                
                if quotes:
                    quotes_text = "🎭 **Мудрость мастеров фотографии:**\n\n"
                    for i, quote in enumerate(quotes, 1):
                        quotes_text += f"**{i}.** *«{quote['text']}»*\n"
                        quotes_text += f"— **{quote['author']}**, {quote['profession']}\n\n"
                    
                    await callback.message.answer(quotes_text)
                else:
                    await callback.message.answer("😔 Не удалось найти новые цитаты. Попробуйте позже.")
            
            except Exception as e:
                logger.error(f"Ошибка получения цитат: {e}")
                await callback.message.answer("❌ Ошибка получения цитат. Попробуйте позже.")
        
        elif data == "detailed_scores":
            # Детальные оценки
            if not session.current_photo_analysis:
                await callback.message.answer("❌ Сначала проанализируйте фото.")
                return
            
            analysis = session.current_photo_analysis
            scores_text = "📊 **Детальные оценки:**\n\n"
            scores_text += f"🎨 **Композиция:** {analysis.composition_score}/10\n"
            scores_text += f"💡 **Освещение:** {analysis.lighting_score}/10\n"
            scores_text += f"📷 **Техника:** {analysis.technical_score}/10\n"
            scores_text += f"⭐ **Общая оценка:** {analysis.overall_score}/10\n\n"
            scores_text += f"🎭 **Настроение:** {analysis.mood}"
            
            await callback.message.answer(scores_text)
            
        elif data == "specific_issues":
            # Конкретные проблемы этого фото
            if not session.current_photo_analysis:
                await callback.message.answer("❌ Сначала проанализируйте фото.")
                return
            
            analysis = session.current_photo_analysis
            if analysis.specific_issues:
                issues_text = "🔧 **Конкретные проблемы этого фото:**\n\n"
                for i, issue in enumerate(analysis.specific_issues, 1):
                    issues_text += f"{i}. {issue}\n"
                await callback.message.answer(issues_text)
            else:
                await callback.message.answer("✅ Серьезных проблем не обнаружено!")
                
        elif data == "composition_help":
            # Помощь по композиции для этого фото
            if not session.current_photo_analysis:
                await callback.message.answer("❌ Сначала проанализируйте фото.")
                return
            
            analysis = session.current_photo_analysis
            comp_text = "📐 **Композиционные советы для вашего фото:**\n\n"
            if analysis.composition_lines:
                for i, line in enumerate(analysis.composition_lines, 1):
                    comp_text += f"{i}. {line}\n"
            else:
                comp_text += "• Используйте правило третей\n"
                comp_text += "• Обратите внимание на ведущие линии\n"
                comp_text += "• Попробуйте разные углы съемки"
            
            await callback.message.answer(comp_text)
        
        elif data == "style_advice":
            # Советы по стилю
            await callback.message.answer(
                "🎨 **Советы по стилю фотографии:**\n\n"
                "• Используйте правило третей для композиции\n"
                "• Экспериментируйте с углами съемки\n"
                "• Обращайте внимание на цветовую гармонию\n"
                "• Создавайте глубину с помощью переднего плана\n"
                "• Используйте симметрию для статичных сцен"
            )
        
        elif data == "technical_advice":
            # Технические советы
            await callback.message.answer(
                "📷 **Технические советы:**\n\n"
                "• Проверьте резкость перед съемкой\n"
                "• Используйте штатив для стабилизации\n"
                "• Настройте баланс белого\n"
                "• Экспериментируйте с выдержкой и диафрагмой\n"
                "• Снимайте в RAW для лучшего качества"
            )
        
        elif data == "new_analysis":
            # Новый анализ
            session.reset_photo_state()
            await callback.message.answer("✅ Готово! Отправьте новое фото для анализа.")
    
    async def start_polling(self):
        """Запускает бота в режиме polling"""
        try:
            # Очистка истекших сессий каждые 5 минут
            asyncio.create_task(self._cleanup_sessions_periodically())
            
            logger.info("Запуск бота в режиме polling...")
            await self.dp.start_polling(self.bot)
        except Exception as e:
            logger.error(f"Ошибка запуска бота: {e}")
    
    async def _cleanup_sessions_periodically(self):
        """Периодическая очистка истекших сессий"""
        while True:
            await asyncio.sleep(300)  # 5 минут
            self.session_store.cleanup_expired_sessions()


async def main():
    """Главная функция"""
    try:
        # Проверяем конфигурацию
        Config.validate()
        
        # Создаем и запускаем бота
        bot = PhotoAdviceBot()
        await bot.start_polling()
    
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
