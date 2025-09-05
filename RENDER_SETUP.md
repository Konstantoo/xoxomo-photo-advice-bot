# 🎨 Деплой Photo Advice Bot на Render.com

## 🚀 **Автоматический деплой готов!**

### 📋 **Шаги для деплоя:**

1. **Идите на**: https://render.com
2. **Войдите** через GitHub аккаунт
3. **New +** → **Web Service**
4. **Connect repository**: `show-my-food-bot`
5. **Auto-deploy**: ✅ (включить)

### ⚙️ **Настройки в Render Dashboard:**

**Build & Deploy:**
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python run_photo_bot.py`

**Environment Variables** (добавить в разделе Environment):
```
TELEGRAM_BOT_TOKEN = [ВАШ_ТЕЛЕГРАМ_ТОКЕН]
OPENAI_API_KEY = [ВАШ_OPENAI_КЛЮЧ]  
PERPLEXITY_API_KEY = [ВАШ_PERPLEXITY_КЛЮЧ]
DEBUG = true
LOG_LEVEL = INFO
```

**📝 Актуальные ключи:**
- Telegram Bot Token: см. @BotFather
- OpenAI API Key: см. platform.openai.com
- Perplexity API Key: см. perplexity.ai

### 🎯 **После деплоя:**
- ✅ Бот запустится автоматически
- ✅ Будет работать 24/7
- ✅ Автоматические обновления при git push

### 🤖 **Тестирование:**
1. Найти бота: `@aI_myphoto_bot`
2. Отправить: `/start`
3. Загрузить фото 📸
4. Получить анализ с цитатами мастеров! 🎭

### 📊 **Новые функции бота:**
- 📸 **Описание конкретного фото** от ИИ
- 🖼️ **Карточка с оригинальным фото** + композиционные схемы
- 💡 **Персональные советы** для вашего кадра
- 🎭 **Цитаты великих мастеров** фотографии
- 📊 **Интерактивные кнопки**: Детальные оценки, Проблемы, Композиция

**🚀 Render.com - идеальная платформа для Telegram ботов!**
