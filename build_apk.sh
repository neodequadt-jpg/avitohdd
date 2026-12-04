#!/bin/bash
# build_apk.sh — скрипт сборки APK через proot-distro Ubuntu
# Запускать из Termux: bash build_apk.sh

set -e

echo "========================================"
echo "  Avito HDD Finder — сборка APK"
echo "========================================"

# Проверяем proot-distro
if ! command -v proot-distro &> /dev/null; then
    echo "[!] proot-distro не установлен. Устанавливаю..."
    pkg install -y proot-distro
fi

# Проверяем Ubuntu
if ! proot-distro list 2>/dev/null | grep -qi ubuntu; then
    echo "[*] Устанавливаю Ubuntu в proot..."
    proot-distro install ubuntu
fi

echo "[*] Запускаю сборку внутри Ubuntu..."
echo "    (первый запуск может занять 10-20 минут — скачивается SDK/NDK)"
echo ""

# Пробрасываем сеть и DNS через --bind
proot-distro login ubuntu --shared-tmp -- \
    --bind /etc/resolv.conf:/etc/resolv.conf \
    -- bash -c "
    set -e
    echo '[*] Обновляю пакеты...'
    apt update -qq
    apt install -y -qq python3 python3-pip build-essential \
        libssl-dev libffi-dev zlib1g-dev libncurses5-dev \
        libsqlite3-dev libreadline-dev libbz2-dev 2>/dev/null || true

    echo '[*] Устанавливаю buildozer...'
    pip3 install --upgrade pip setuptools wheel -q 2>/dev/null || pip3 install --upgrade pip setuptools wheel -q --break-system-packages
    pip3 install buildozer cython -q 2>/dev/null || pip3 install buildozer cython -q --break-system-packages

    echo '[*] Перехожу в папку проекта...'
    PROJECT_DIR=\$(find /home /root /data -name 'buildozer.spec' -path '*/avitohdd/*' 2>/dev/null | head -1 | xargs dirname)
    if [ -z \"\$PROJECT_DIR\" ]; then
        mkdir -p /home/builder
        ln -sf /data/data/com.termux/files/home/avitohdd /home/builder/avitohdd
        PROJECT_DIR=/home/builder/avitohdd
    fi
    cd \"\$PROJECT_DIR\"

    echo \"[*] Текущая директория: \$(pwd)\"
    ls -la

    echo ''
    echo '[*] Запускаю buildozer android debug...'
    buildozer android debug

    echo ''
    echo '[✓] Сборка завершена! APK в bin/'
    ls -la bin/*.apk 2>/dev/null || echo '[!] APK не найден в bin/'
"

echo ""
echo "========================================"
echo "  Готово! Проверьте папку bin/"
echo "========================================"