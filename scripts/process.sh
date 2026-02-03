#!/bin/bash
set -e

# PATH для systemd (claude, uv, npx в ~/.local/bin и node)
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
export HOME="/home/shima"

# Пути
PROJECT_DIR="/home/shima/projects/agent-second-brain"
VAULT_DIR="$PROJECT_DIR/vault"
ENV_FILE="$PROJECT_DIR/.env"

# Загружаем переменные окружения
if [ -f "$ENV_FILE" ]; then
    export $(grep -v '^#' "$ENV_FILE" | xargs)
fi

# Проверяем токен
if [ -z "$TELEGRAM_BOT_TOKEN" ]; then
    echo "ERROR: TELEGRAM_BOT_TOKEN not set"
    exit 1
fi

# Дата и chat_id
TODAY=$(date +%Y-%m-%d)
CHAT_ID="${ALLOWED_USER_IDS//[\[\]]/}"  # убираем скобки из [123456]

cd "$PROJECT_DIR"  # MCP настроен для корня проекта

echo "=== d-brain processing for $TODAY ==="

# Запускаем Claude с --dangerously-skip-permissions и MCP
REPORT=$(claude --print --dangerously-skip-permissions \
    --mcp-config "$PROJECT_DIR/mcp-config.json" \
    -p "Today is $TODAY. Execute daily processing according to dbrain-processor skill." \
    2>&1) || true

echo "=== Claude output ==="
echo "$REPORT"
echo "===================="

# Git коммит
git add -A
git commit -m "chore: process daily $TODAY" || true
git push || true

# Отправляем в Telegram
if [ -n "$REPORT" ] && [ -n "$CHAT_ID" ]; then
    echo "=== Sending to Telegram ==="
    curl -s -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage" \
        -d "chat_id=$CHAT_ID" \
        -d "text=$REPORT" \
        -d "parse_mode=HTML" || \
    # Запасной вариант: отправляем без HTML-парсинга
    curl -s -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage" \
        -d "chat_id=$CHAT_ID" \
        -d "text=$REPORT"
fi

echo "=== Done ==="
