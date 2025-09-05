from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from typing import List


class AdviceRenderer:
    """Рендерер карточек с советами по фотографии"""
    
    def __init__(self):
        self.card_width = 1280
        self.card_height = 720
        
        # Цветовая схема
        self.colors = {
            'background': '#FFFFFF',
            'primary': '#2C3E50',
            'secondary': '#3498DB',
            'accent': '#E74C3C',
            'success': '#27AE60',
            'warning': '#F39C12',
            'text_primary': '#2C3E50',
            'text_secondary': '#7F8C8D',
            'border': '#BDC3C7',
            'gradient_start': '#667eea',
            'gradient_end': '#764ba2'
        }
    
    def render_advice_card(self, analysis_result, quote=None, original_image_data: bytes = None) -> bytes:
        """Создает красивую карточку с советами по фотографии"""
        try:
            if original_image_data:
                # Создаем карточку с оригинальным фото и наложенными схемами
                return self._render_photo_with_overlay(analysis_result, original_image_data, quote)
            else:
                # Создаем обычную карточку без фото
                return self._render_simple_card(analysis_result, quote)
        except Exception as e:
            print(f"Ошибка создания карточки: {e}")
            return self._create_error_card()
    
    def _render_simple_card(self, analysis_result, quote=None) -> bytes:
        """Создает простую карточку без фото"""
        # Создаем изображение
        img = Image.new('RGB', (self.card_width, self.card_height), self.colors['background'])
        draw = ImageDraw.Draw(img)
        
        # Создаем градиентный фон
        self._draw_gradient_background(draw)
        
        # Заголовок
        self._draw_header(draw, "📸 Анализ фотографии")
        
        # Основная информация
        self._draw_scores(draw, analysis_result)
        
        # Главный совет
        self._draw_main_advice(draw, analysis_result.main_advice)
        
        # Цитата мастера (если есть)
        if quote:
            self._draw_master_quote(draw, quote)
        else:
            # Дополнительные советы (если нет цитаты)
            if analysis_result.additional_advice:
                self._draw_additional_advice(draw, analysis_result.additional_advice)
        
        # Подвал
        self._draw_footer(draw)
        
        # Сохраняем в байты
        img_byte_arr = BytesIO()
        img.save(img_byte_arr, format='PNG', quality=95)
        img_byte_arr.seek(0)
        
        return img_byte_arr.getvalue()
    
    def _render_photo_with_overlay(self, analysis_result, original_image_data: bytes, quote=None) -> bytes:
        """Создает карточку с оригинальным фото и наложенными схемами"""
        try:
            # Загружаем оригинальное фото
            original_img = Image.open(BytesIO(original_image_data))
            
            # Изменяем размер для карточки (сохраняем пропорции)
            aspect_ratio = original_img.width / original_img.height
            if aspect_ratio > 16/9:  # широкое фото
                new_width = self.card_width
                new_height = int(new_width / aspect_ratio)
            else:  # высокое фото
                new_height = self.card_height
                new_width = int(new_height * aspect_ratio)
            
            # Масштабируем фото
            resized_img = original_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Создаем основу карточки
            card_img = Image.new('RGB', (self.card_width, self.card_height), self.colors['background'])
            
            # Центрируем фото на карточке
            x_offset = (self.card_width - new_width) // 2
            y_offset = (self.card_height - new_height) // 2
            card_img.paste(resized_img, (x_offset, y_offset))
            
            # Создаем полупрозрачный оверлей для текста
            overlay = Image.new('RGBA', (self.card_width, self.card_height), (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)
            
            # Рисуем композиционные линии
            self._draw_composition_lines(overlay_draw, analysis_result)
            
            # Добавляем текстовую информацию в углу
            self._draw_compact_info(overlay_draw, analysis_result, quote)
            
            # Накладываем оверлей на фото
            card_img = Image.alpha_composite(card_img.convert('RGBA'), overlay).convert('RGB')
            
            # Сохраняем в байты
            img_byte_arr = BytesIO()
            card_img.save(img_byte_arr, format='PNG', quality=95)
            img_byte_arr.seek(0)
            
            return img_byte_arr.getvalue()
            
        except Exception as e:
            print(f"Ошибка создания карточки с фото: {e}")
            # Возвращаем простую карточку в случае ошибки
            return self._render_simple_card(analysis_result, quote)
    
    def _draw_composition_lines(self, draw, analysis_result):
        """Рисует композиционные линии поверх фото"""
        # Цвет линий - полупрозрачный белый
        line_color = (255, 255, 255, 120)
        line_width = 2
        
        # Линии правила третей
        third_width = self.card_width // 3
        third_height = self.card_height // 3
        
        # Вертикальные линии
        draw.line([(third_width, 0), (third_width, self.card_height)], fill=line_color, width=line_width)
        draw.line([(third_width * 2, 0), (third_width * 2, self.card_height)], fill=line_color, width=line_width)
        
        # Горизонтальные линии
        draw.line([(0, third_height), (self.card_width, third_height)], fill=line_color, width=line_width)
        draw.line([(0, third_height * 2), (self.card_width, third_height * 2)], fill=line_color, width=line_width)
        
        # Точки пересечения (золотые точки)
        point_radius = 4
        points = [
            (third_width, third_height),
            (third_width * 2, third_height),
            (third_width, third_height * 2),
            (third_width * 2, third_height * 2)
        ]
        
        for point in points:
            x, y = point
            draw.ellipse([x-point_radius, y-point_radius, x+point_radius, y+point_radius], 
                        fill=(255, 215, 0, 150))  # Золотой цвет
    
    def _draw_compact_info(self, draw, analysis_result, quote=None):
        """Рисует компактную информацию в углу карточки"""
        # Создаем полупрозрачный фон для текста
        info_width = 300
        info_height = 150
        x = self.card_width - info_width - 20
        y = 20
        
        # Фон для текста
        draw.rectangle([x-10, y-10, x+info_width+10, y+info_height+10], 
                      fill=(0, 0, 0, 180))
        
        try:
            # Загружаем шрифты с fallback
            title_font = self._get_font(24)
            text_font = self._get_font(16)
        except:
            title_font = text_font = None
        
        # Заголовок
        draw.text((x, y), f"⭐ {analysis_result.overall_score}/10", 
                 fill=(255, 255, 255, 255), font=title_font)
        
        # Главный совет (сокращенный)
        advice_short = analysis_result.main_advice[:50] + "..." if len(analysis_result.main_advice) > 50 else analysis_result.main_advice
        draw.text((x, y + 35), advice_short, fill=(255, 255, 255, 200), font=text_font)
        
        # Цитата (если есть)
        if quote:
            quote_short = f'"{quote["text"][:40]}..."' if len(quote["text"]) > 40 else f'"{quote["text"]}"'
            draw.text((x, y + 70), quote_short, fill=(255, 215, 0, 200), font=text_font)
            draw.text((x, y + 95), f"— {quote['author']}", fill=(255, 215, 0, 150), font=text_font)
    
    def _get_font(self, size):
        """Получает шрифт с fallback"""
        font_paths = [
            "/System/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/ArialHB.ttc", 
            "/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc"
        ]
        
        for font_path in font_paths:
            try:
                return ImageFont.truetype(font_path, size)
            except:
                continue
        
        # Fallback на системный шрифт
        try:
            return ImageFont.load_default()
        except:
            return None
    
    def _create_error_card(self) -> bytes:
        """Создает карточку с ошибкой"""
        img = Image.new('RGB', (self.card_width, self.card_height), (200, 200, 200))
        draw = ImageDraw.Draw(img)
        
        try:
            font = self._get_font(32)
            draw.text((self.card_width//2 - 100, self.card_height//2 - 20), 
                     "❌ Ошибка создания карточки", fill=(100, 100, 100), font=font)
        except:
            pass
        
        img_byte_arr = BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()
    
    def _draw_gradient_background(self, draw):
        """Рисует градиентный фон"""
        for y in range(self.card_height):
            # Создаем градиент от синего к фиолетовому
            ratio = y / self.card_height
            r = int(102 + (118 - 102) * ratio)  # 667eea -> 764ba2
            g = int(126 + (75 - 126) * ratio)
            b = int(234 + (162 - 234) * ratio)
            
            color = (r, g, b)
            draw.line([(0, y), (self.card_width, y)], fill=color)
    
    def _draw_header(self, draw, title):
        """Рисует заголовок карточки"""
        try:
            # Загружаем шрифт (пробуем разные пути)
            font_paths = [
                "/System/Library/Fonts/Arial.ttf",
                "/System/Library/Fonts/ArialHB.ttc",
                "/Library/Fonts/Arial.ttf",
                "/System/Library/Fonts/Helvetica.ttc"
            ]
            
            title_font = None
            subtitle_font = None
            
            for font_path in font_paths:
                try:
                    title_font = ImageFont.truetype(font_path, 48)
                    subtitle_font = ImageFont.truetype(font_path, 24)
                    break
                except:
                    continue
            
            if not title_font:
                raise Exception("No font found")
                
        except:
            # Fallback шрифты
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
        
        # Заголовок
        title_bbox = draw.textbbox((0, 0), title, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (self.card_width - title_width) // 2
        title_y = 40
        
        # Тень для заголовка
        draw.text((title_x + 2, title_y + 2), title, font=title_font, fill=(0, 0, 0, 100))
        draw.text((title_x, title_y), title, font=title_font, fill=self.colors['background'])
        
        # Подзаголовок
        subtitle_text = "💡 Советы по улучшению"
        subtitle_bbox = draw.textbbox((0, 0), subtitle_text, font=subtitle_font)
        subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
        subtitle_x = (self.card_width - subtitle_width) // 2
        subtitle_y = title_y + 60
        
        draw.text((subtitle_x, subtitle_y), subtitle_text, font=subtitle_font, fill=self.colors['background'])
    
    def _draw_scores(self, draw, analysis_result):
        """Рисует оценки по разным критериям"""
        try:
            score_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 32)
            label_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
        except:
            score_font = ImageFont.load_default()
            label_font = ImageFont.load_default()
        
        # Позиция начала
        start_y = 150
        line_height = 50
        left_margin = 80
        right_margin = self.card_width - 80
        
        # Фон для оценок
        score_bg_height = 200
        draw.rounded_rectangle(
            [left_margin - 20, start_y - 20, right_margin + 20, start_y + score_bg_height],
            radius=15,
            fill=(255, 255, 255, 200)
        )
        
        # Оценки
        scores = [
            ("📐", "Композиция", analysis_result.composition_score, self.colors['primary']),
            ("💡", "Освещение", analysis_result.lighting_score, self.colors['warning']),
            ("⚙️", "Техника", analysis_result.technical_score, self.colors['success']),
            ("⭐", "Общая", analysis_result.overall_score, self.colors['accent'])
        ]
        
        for i, (emoji, label, score, color) in enumerate(scores):
            y = start_y + i * line_height
            
            # Эмодзи
            draw.text((left_margin, y), emoji, font=score_font, fill=color)
            
            # Название
            draw.text((left_margin + 50, y + 5), label, font=label_font, fill=self.colors['text_primary'])
            
            # Оценка
            score_text = f"{score}/10"
            score_bbox = draw.textbbox((0, 0), score_text, font=score_font)
            score_width = score_bbox[2] - score_bbox[0]
            score_x = right_margin - score_width
            draw.text((score_x, y), score_text, font=score_font, fill=color)
            
            # Прогресс-бар
            bar_width = 200
            bar_height = 8
            bar_x = right_margin - bar_width - 80
            bar_y = y + 15
            
            # Фон прогресс-бара
            draw.rounded_rectangle(
                [bar_x, bar_y, bar_x + bar_width, bar_y + bar_height],
                radius=4,
                fill=self.colors['border']
            )
            
            # Заполнение прогресс-бара
            fill_width = int((score / 10) * bar_width)
            if fill_width > 0:
                draw.rounded_rectangle(
                    [bar_x, bar_y, bar_x + fill_width, bar_y + bar_height],
                    radius=4,
                    fill=color
                )
    
    def _draw_main_advice(self, draw, main_advice):
        """Рисует главный совет"""
        try:
            advice_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
            title_font = ImageFont.truetype("/System/Library/Fonts/Arial Bold.ttf", 28)
        except:
            advice_font = ImageFont.load_default()
            title_font = ImageFont.load_default()
        
        # Позиция
        advice_y = 380
        left_margin = 60
        right_margin = self.card_width - 60
        
        # Фон для совета
        advice_bg_height = 120
        draw.rounded_rectangle(
            [left_margin - 15, advice_y - 15, right_margin + 15, advice_y + advice_bg_height],
            radius=12,
            fill=(255, 255, 255, 180)
        )
        
        # Заголовок совета
        advice_title = "💡 Главный совет"
        draw.text((left_margin, advice_y), advice_title, font=title_font, fill=self.colors['primary'])
        
        # Текст совета (обрезаем если слишком длинный)
        advice_text = main_advice
        if len(advice_text) > 150:
            advice_text = advice_text[:150] + "..."
        
        # Разбиваем текст на строки
        words = advice_text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            bbox = draw.textbbox((0, 0), test_line, font=advice_font)
            if bbox[2] - bbox[0] < right_margin - left_margin:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Рисуем строки
        for i, line in enumerate(lines[:3]):  # Максимум 3 строки
            y = advice_y + 35 + i * 25
            draw.text((left_margin, y), line, font=advice_font, fill=self.colors['text_primary'])
    
    def _draw_additional_advice(self, draw, additional_advice):
        """Рисует дополнительные советы"""
        try:
            advice_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 20)
            title_font = ImageFont.truetype("/System/Library/Fonts/Arial Bold.ttf", 24)
        except:
            advice_font = ImageFont.load_default()
            title_font = ImageFont.load_default()
        
        # Позиция
        advice_y = 520
        left_margin = 60
        right_margin = self.card_width - 60
        
        # Заголовок
        advice_title = "🔧 Дополнительные советы"
        draw.text((left_margin, advice_y), advice_title, font=title_font, fill=self.colors['primary'])
        
        # Советы (максимум 2)
        for i, advice in enumerate(additional_advice[:2]):
            y = advice_y + 30 + i * 25
            bullet_text = f"• {advice}"
            
            # Обрезаем если слишком длинный
            if len(bullet_text) > 80:
                bullet_text = bullet_text[:80] + "..."
            
            draw.text((left_margin, y), bullet_text, font=advice_font, fill=self.colors['text_primary'])
    
    def _draw_master_quote(self, draw, quote):
        """Рисует цитату мастера фотографии"""
        try:
            quote_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 22)
            author_font = ImageFont.truetype("/System/Library/Fonts/Arial Bold.ttf", 20)
            title_font = ImageFont.truetype("/System/Library/Fonts/Arial Bold.ttf", 24)
        except:
            quote_font = ImageFont.load_default()
            author_font = ImageFont.load_default()
            title_font = ImageFont.load_default()
        
        # Позиция
        quote_y = 420
        left_margin = 60
        right_margin = self.card_width - 60
        
        # Фон для цитаты
        quote_bg_height = 140
        draw.rounded_rectangle(
            [left_margin - 15, quote_y - 15, right_margin + 15, quote_y + quote_bg_height],
            radius=12,
            fill=(255, 255, 255, 190)
        )
        
        # Заголовок цитаты
        quote_title = "🎭 Слова мастера"
        draw.text((left_margin, quote_y), quote_title, font=title_font, fill=self.colors['primary'])
        
        # Текст цитаты (обрезаем если слишком длинный)
        quote_text = f"«{quote['text']}»"
        if len(quote_text) > 120:
            quote_text = quote_text[:120] + "...»"
        
        # Разбиваем текст на строки
        words = quote_text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            bbox = draw.textbbox((0, 0), test_line, font=quote_font)
            if bbox[2] - bbox[0] < right_margin - left_margin - 20:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Рисуем строки цитаты
        for i, line in enumerate(lines[:2]):  # Максимум 2 строки
            y = quote_y + 30 + i * 24
            draw.text((left_margin, y), line, font=quote_font, fill=self.colors['text_primary'])
        
        # Автор цитаты
        author_text = f"— {quote['author']}, {quote['profession']}"
        author_y = quote_y + 85
        draw.text((left_margin, author_y), author_text, font=author_font, fill=self.colors['secondary'])
        
        # Контекст (если есть место)
        if quote.get('context') and len(lines) <= 1:
            context_y = quote_y + 110
            context_text = f"💡 {quote['context'][:50]}..."
            try:
                context_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
            except:
                context_font = ImageFont.load_default()
            draw.text((left_margin, context_y), context_text, font=context_font, fill=self.colors['text_secondary'])
    
    def _draw_footer(self, draw):
        """Рисует подвал карточки"""
        try:
            footer_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 18)
        except:
            footer_font = ImageFont.load_default()
        
        footer_text = "📸 Photo Advice Bot • Советы по фотографии"
        footer_bbox = draw.textbbox((0, 0), footer_text, font=footer_font)
        footer_width = footer_bbox[2] - footer_bbox[0]
        footer_x = (self.card_width - footer_width) // 2
        footer_y = self.card_height - 40
        
        draw.text((footer_x, footer_y), footer_text, font=footer_font, fill=self.colors['text_secondary'])
    
    def _create_simple_card(self, analysis_result) -> bytes:
        """Создает простую карточку в случае ошибки"""
        try:
            img = Image.new('RGB', (self.card_width, self.card_height), self.colors['background'])
            draw = ImageDraw.Draw(img)
            
            # Простой текст
            text = f"📸 Анализ фотографии\n\n"
            text += f"Композиция: {analysis_result.composition_score}/10\n"
            text += f"Освещение: {analysis_result.lighting_score}/10\n"
            text += f"Техника: {analysis_result.technical_score}/10\n"
            text += f"Общая оценка: {analysis_result.overall_score}/10\n\n"
            text += f"Совет: {analysis_result.main_advice}"
            
            draw.text((50, 50), text, fill=self.colors['text_primary'])
            
            img_byte_arr = BytesIO()
            img.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            return img_byte_arr.getvalue()
        except:
            # В крайнем случае возвращаем пустое изображение
            img = Image.new('RGB', (self.card_width, self.card_height), self.colors['background'])
            img_byte_arr = BytesIO()
            img.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            return img_byte_arr.getvalue()
