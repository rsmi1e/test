#!/bin/bash

# =============================================================================
# Agent Second Brain - Скрипт начальной загрузки
# =============================================================================
# Скачивает setup.sh и запускает его корректно (не через pipe)
#
# Использование:
#   curl -fsSL https://raw.githubusercontent.com/smixs/agent-second-brain/main/bootstrap.sh | bash
# =============================================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m'

echo ""
echo -e "${CYAN}Agent Second Brain - Bootstrap${NC}"
echo ""

# Проверяем, запущен ли от root
if [ "$EUID" -eq 0 ]; then
    echo -e "${RED}[X] Do not run as root!${NC}"
    echo "    Create a user first: adduser myuser && usermod -aG sudo myuser"
    echo "    Then: su - myuser"
    exit 1
fi

# Всегда скачиваем из оригинального репозитория
SETUP_URL="https://raw.githubusercontent.com/smixs/agent-second-brain/main/setup.sh"

echo "Downloading setup script..."

# Создаём временный файл
TEMP_SCRIPT=$(mktemp /tmp/setup-XXXXXX.sh)

# Скачиваем скрипт установки
if command -v curl &> /dev/null; then
    curl -fsSL "$SETUP_URL" -o "$TEMP_SCRIPT"
elif command -v wget &> /dev/null; then
    wget -q "$SETUP_URL" -O "$TEMP_SCRIPT"
else
    echo -e "${RED}[X] Neither curl nor wget found${NC}"
    echo "    Install: sudo apt install curl"
    exit 1
fi

if [ ! -s "$TEMP_SCRIPT" ]; then
    echo -e "${RED}[X] Failed to download setup script${NC}"
    rm -f "$TEMP_SCRIPT"
    exit 1
fi

echo -e "${GREEN}[OK] Downloaded${NC}"
echo ""

# Делаем исполняемым и запускаем КОРРЕКТНО (не через pipe!)
# exec заменяет текущий процесс, поэтому stdin работает нормально
chmod +x "$TEMP_SCRIPT"
exec bash "$TEMP_SCRIPT"
