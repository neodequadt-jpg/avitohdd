#!/bin/bash
# quick_test.sh — быстрый тест парсера без сборки APK
# Запускать из Termux: bash quick_test.sh

set -e

cd "$(dirname "$0")"

echo "========================================"
echo "  Быстрый тест парсера Avito HDD"
echo "========================================"

# Проверяем Python
if ! command -v python3 &> /dev/null; then
    echo "[!] Python3 не найден. Устанавливаю..."
    pkg install -y python
fi

# Проверяем bs4
python3 -c "import bs4" 2>/dev/null || {
    echo "[*] Устанавливаю beautifulsoup4..."
    pip install beautifulsoup4
}

echo ""
echo "[*] Тестирую парсер на test_fixture.html..."
python3 parser.py

echo ""
echo "[*] Результат в hdd_avito.json:"
cat hdd_avito.json

echo ""
echo "========================================"
echo "  Тест завершён"
echo "========================================"