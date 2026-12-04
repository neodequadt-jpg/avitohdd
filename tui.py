#!/usr/bin/env python3
"""
TUI HDD Finder — простое текстовое меню для Termux
Показывает спарсенные объявления с ссылками
"""

import json
import os
import subprocess
import sys

PROJECT_DIR = "/data/data/com.termux/files/home/avitohdd"
JSON_PATH = os.path.join(PROJECT_DIR, "hdd_avito.json")


def load_results():
    if not os.path.exists(JSON_PATH):
        return []
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def clear():
    os.system("clear")


def header():
    print("=" * 60)
    print(" АВИТО ПОИСК HDD (5+ TB, <= 5000 RUB)")
    print("=" * 60)
    print(" №  Название                     Цена     Объем")
    print("-" * 60)


def show_items(results):
    for i, item in enumerate(results, 1):
        title = item.get("title", "N/A")
        if len(title) > 26:
            title = title[:26] + "..."
        price = item.get("price", "N/A")
        size = item.get("size_tb", None)
        size_str = f"{size} TB" if size else "?"
        print(f" {i}. {title:<32} {price:>6} rub  {size_str:>6}")
    print("-" * 60)


def show_menu():
    print()
    print(" Команды:")
    print("   1..N  - показать ссылку на объявление")
    print("   R     - обновить (запустить парсер)")
    print("   Q     - выход")
    print()


def show_link(item):
    print("=" * 60)
    print(" ССЫЛКА НА ОБЪЯВЛЕНИЕ")
    print("=" * 60)
    print(f"  Название: {item.get('title', 'N/A')}")
    print(f"  Цена: {item.get('price', 'N/A')} RUB")
    print(f"  Объем: {item.get('size_tb', '?')} TB")
    print("-" * 60)
    print(f"  {item.get('url', '')}")
    print("=" * 60)
    print()
    print("  Скопируйте ссылку выше и откройте в браузере.")
    print()


def main():
    results = load_results()

    if not results:
        print("=" * 60)
        print("  НЕТ ДАННЫХ")
        print("=" * 60)
        print("  Файл hdd_avito.json пуст или не найден.")
        print("  Запустите парсер: python3 parser.py")
        print("=" * 60)
        try:
            input("\nНажмите Enter для выхода...")
        except EOFError:
            pass
        return

    while True:
        clear()
        header()
        show_items(results)
        show_menu()

        try:
            choice = input("  > ").strip().lower()
        except EOFError:
            print("\n  Выход.")
            break

        if choice == "q":
            print("\n  До свидания!")
            break
        elif choice == "r":
            print("\n  Запуск парсера...")
            subprocess.run(["python3", "/data/data/com.termux/files/home/avitohdd/parser.py"])
            results = load_results()
            if not results:
                print("\n  Парсер вернул 0 результатов.")
                try:
                    input("\nНажмите Enter...")
                except EOFError:
                    break
        elif choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(results):
                show_link(results[idx - 1])
                try:
                    input("Нажмите Enter для возврата...")
                except EOFError:
                    break
            else:
                print("\n  Неверный номер.")
                try:
                    input("Нажмите Enter...")
                except EOFError:
                    break
        else:
            print("\n  Неверная команда.")
            try:
                input("Нажмите Enter...")
            except EOFError:
                break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Выход.")