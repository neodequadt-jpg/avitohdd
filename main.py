#!/usr/bin/env python3
"""
main.py — Kivy приложение для поиска HDD на Avito
Использует parser.py (avito-sdk) для поиска 5+ TB ≤ 5000 ₽
"""

import threading
from pathlib import Path

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.clock import Clock

# Импортируем функцию main из parser
from parser import main as run_parser


class ParserApp(App):
    def build(self):
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Заголовок
        header = Label(
            text='Avito HDD Finder — 5+ TB, ≤ 5000 ₽',
            size_hint_y=None,
            height=40,
            font_size=18,
            bold=True,
            color=(0.1, 0.1, 0.6, 1)
        )
        layout.add_widget(header)

        self.button = Button(
            text='Найти HDD',
            size_hint_y=None,
            height=50,
            font_size=16
        )
        self.button.bind(on_press=self.start_search)

        self.scroll = ScrollView()
        self.text_input = TextInput(
            text='Нажмите «Найти HDD» для запуска парсера.\n'
                 'Поиск займёт ~1-2 минуты (паузы между запросами к Avito).',
            size_hint_y=1,
            readonly=True,
            font_size=14,
        )
        self.scroll.add_widget(self.text_input)

        layout.add_widget(self.button)
        layout.add_widget(self.scroll)

        return layout

    def start_search(self, instance):
        self.button.disabled = True
        self.button.text = 'Поиск...'
        self.text_input.text = 'Запуск парсера Avito HDD...\n\n'

        def run_parser_thread():
            try:
                app_dir = Path(self.user_data_dir)
                json_path = app_dir / 'hdd_avito.json'
                
                self.update_text('Поиск через avito-sdk...\n(несколько запросов с паузами 10с)\n\n')

                # Вызываем parser.main() — он сам ищет через SDK, фильтрует и сохраняет JSON
                filtered = run_parser(json_path=str(json_path))

                # Формируем вывод
                if filtered:
                    output = "РЕЗУЛЬТАТЫ ПОИСКА\n" + "=" * 50 + "\n\n"
                    for i, item in enumerate(filtered, 1):
                        title = getattr(item, 'title', 'N/A')
                        price = getattr(item, '_price', 'N/A')
                        size_gb = getattr(item, '_size_gb', None)
                        size_tb = round(size_gb / 1000, 1) if size_gb else None
                        url = getattr(item, 'url', '')
                        output += f"{i}. {title}\n"
                        output += f"   Цена: {price} ₽\n"
                        if size_tb:
                            output += f"   Объём: {size_tb} TB\n"
                        else:
                            output += "   Объём: не определен\n"
                        output += f"   Ссылка: {url}\n\n"
                    output += f"\nJSON сохранён: {json_path}\n"
                else:
                    output = "Объявления не найдены по критериям (5+ TB, ≤ 5000 ₽).\n\n"
                    output += "Попробуйте запустить поиск позже — Avito может временно блокировать запросы."

                self.update_text(output)

            except Exception as e:
                import traceback
                tb = traceback.format_exc()
                self.update_text(f"Критическая ошибка:\n{e}\n\n{tb}")

            finally:
                Clock.schedule_once(lambda dt: setattr(self.button, 'disabled', False))
                Clock.schedule_once(lambda dt: setattr(self.button, 'text', 'Найти HDD'))

        threading.Thread(target=run_parser_thread, daemon=True).start()

    def update_text(self, text):
        Clock.schedule_once(lambda dt: setattr(self.text_input, 'text', text))


if __name__ == '__main__':
    ParserApp().run()