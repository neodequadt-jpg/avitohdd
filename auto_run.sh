#!/bin/bash
# Автоматический запуск шагов парсера Avito HDD
# Использование: bash auto_run.sh

set -e

PROJECT_DIR="/data/data/com.termux/files/home/avitohdd"
AVITO_URL="https://www.avito.ru/rossiya/tovary_dlya_kompyutera-ASgBAgICAkSSA8gQ8AeQ?cd=1&q=%D0%B6%D0%B5%D1%81%D1%82%D0%BA%D0%B8%D0%B9%20%D0%B4%D0%B8%D1%81%D0%BA"

echo "=== Автоматический запуск парсера Avito HDD ==="
echo ""

# Шаг 1: Открыть в Mozilla
echo "[1/5] Открываю Avito в Mozilla..."
termux-open-url "$AVITO_URL"
echo "   Страница открыта. Нужно прокрутить вниз для загрузки объявлений."
echo ""

# Шаг 2: Инструкция
echo "[2/5] В браузере Mozilla:"
echo "   ⋮ (меню) → Поделиться → Сохранить страницу как HTML"
echo "   Сохрани как 'avito_search.html' в папке 'Загрузки'"
echo ""

# Шаг 3: Копировать файл (после того как пользователь сохранит)
echo "[3/5] После сохранения в браузере нажми Enter чтобы продолжить..."
read -p "   Нажми Enter когда файл сохранен в Загрузки..." dummy

echo "   Копирую файл в проект..."
termux-setup-storage 2>/dev/null || true
cp ~/storage/downloads/avito_search.html "$PROJECT_DIR/avito_search.html" 2>/dev/null || {
    echo "   Ошибка: файл не найден в ~/storage/downloads/avito_search.html"
    echo "   Попробуй вручную: cp ~/storage/downloads/avito_search.html $PROJECT_DIR/"
    exit 1
}
echo "   Файл скопирован: $PROJECT_DIR/avito_search.html"
echo ""

# Шаг 4: Запуск парсера
echo "[4/5] Запускаю парсер..."
python3 "$PROJECT_DIR/parser.py" -f "$PROJECT_DIR/avito_search.html"
echo ""

# Шаг 5: Сохранение результата
echo "[5/5] Сохраняю результат в results.txt..."
python3 "$PROJECT_DIR/parser.py" -f "$PROJECT_DIR/avito_search.html" > "$PROJECT_DIR/results.txt"
echo "   Результат сохранен в $PROJECT_DIR/results.txt"
echo ""

echo "=== Готово! ==="
cat "$PROJECT_DIR/results.txt"