# Руководство по настройке VPS

Запуск Agent Second Brain 24/7 на виртуальном сервере.

## Требования

- VPS с Ubuntu 22.04+ (минимум 1ГБ RAM, рекомендуется 2ГБ)
- Доступ root или sudo
- SSH-клиент

## Рекомендуемые VPS-провайдеры

| Провайдер | Цена | Регион |
|-----------|------|--------|
| Contabo | от $5/мес | Европа |
| Hetzner | от $4/мес | Европа |
| DigitalOcean | от $6/мес | Глобально |
| Vultr | от $5/мес | Глобально |

---

## Шаг 1: Подключение к серверу

После покупки VPS вы получите:
- IP-адрес (например, `162.55.123.45`)
- Пароль root

Подключитесь по SSH:

```bash
ssh root@162.55.123.45
```

Введите пароль (символы не отображаются — это нормально).

---

## Шаг 2: Создание пользователя

Никогда не работайте под root. Создайте обычного пользователя:

```bash
# Создать пользователя (замените "myuser" на ваше имя)
adduser myuser

# Следуйте подсказкам:
# - Введите пароль (дважды)
# - Остальные поля можно пропустить (Enter)

# Дать права sudo
usermod -aG sudo myuser

# Переключиться на нового пользователя
su - myuser
```

---

## Шаг 3: Обновление системы

```bash
sudo apt update && sudo apt upgrade -y
```

---

## Шаг 4: Установка базовых инструментов

```bash
# Git
sudo apt install -y git

# Curl и wget
sudo apt install -y curl wget

# Инструменты сборки
sudo apt install -y build-essential

# Проверка
git --version
```

---

## Шаг 5: Установка Python 3.12

```bash
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3.12-dev

# Проверка
python3.12 --version
```

---

## Шаг 6: Установка uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc

# Проверка
uv --version
```

---

## Шаг 7: Установка Node.js

Требуется для MCP-серверов (интеграция с Todoist):

```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Проверка
node --version
npm --version
```

---

## Шаг 8: Установка Claude CLI

```bash
npm install -g @anthropic-ai/claude-code

# Проверка
which claude
claude --version

# Аутентификация
claude auth login
```

После `claude auth login`:
1. Появится URL
2. Скопируйте и откройте его в браузере на компьютере
3. Войдите в аккаунт Anthropic
4. Разрешите доступ
5. Вернитесь в терминал — он подтвердит

---

## Шаг 9: Клонирование проекта

```bash
cd ~
mkdir -p projects
cd projects

git clone https://github.com/smixs/agent-second-brain.git
cd agent-second-brain

ls -la
```

---

## Шаг 10: Установка зависимостей

```bash
uv sync

# Проверка
uv run python -c "import aiogram; print('aiogram OK')"
```

---

## Шаг 11: Получение токенов

### Токен Telegram-бота

1. Откройте Telegram
2. Найдите `@BotFather`
3. Отправьте `/newbot`
4. Введите имя и username бота
5. Скопируйте токен

### Ваш Telegram User ID

1. Найдите `@userinfobot` в Telegram
2. Отправьте любое сообщение
3. Скопируйте ID-номер

### Deepgram API Key

1. Перейдите на https://console.deepgram.com/
2. Зарегистрируйтесь (бесплатно $200 на старт)
3. Settings → API Keys
4. Создайте ключ и скопируйте

### Todoist API Token (опционально)

1. Перейдите на https://todoist.com/
2. Settings → Integrations → Developer
3. Скопируйте API-токен

---

## Шаг 12: Настройка окружения

```bash
nano ~/projects/agent-second-brain/.env
```

Вставьте (замените на ваши значения):

```bash
TELEGRAM_BOT_TOKEN=7123456789:AAHdN8J2K4m5N6o7P8q9R0s1T2u3V4w5X6y
DEEPGRAM_API_KEY=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0
TODOIST_API_KEY=
VAULT_PATH=./vault
ALLOWED_USER_IDS=[123456789]
```

Сохраните: `Ctrl+O`, `Enter`, `Ctrl+X`

---

## Шаг 13: Очистка примеров Vault

```bash
cd ~/projects/agent-second-brain

rm -rf vault/daily/*
rm -rf vault/thoughts/ideas/*
rm -rf vault/thoughts/projects/*
rm -rf vault/thoughts/learnings/*
rm -rf vault/thoughts/reflections/*
rm -rf vault/summaries/*
rm -rf vault/attachments/*
```

---

## Шаг 14: Настройка целей

Отредактируйте цели под себя:

```bash
nano vault/goals/0-vision-3y.md    # 3-летнее видение
nano vault/goals/1-yearly-2026.md  # Годовые цели
nano vault/goals/2-monthly.md      # Месячные приоритеты
nano vault/goals/3-weekly.md       # Фокус на неделю
```

---

## Шаг 15: Тестовый запуск

```bash
cd ~/projects/agent-second-brain
uv run python -m d_brain
```

Должно показать:
```
INFO:aiogram.dispatcher:Start polling
INFO:aiogram.dispatcher:Run polling for bot @your_bot_name
```

Протестируйте в Telegram:
- Найдите вашего бота
- Отправьте `/start`
- Отправьте голосовое сообщение

Остановите через `Ctrl+C`.

---

## Шаг 16: Настройка автозапуска (systemd)

### Сервис бота

```bash
sudo nano /etc/systemd/system/d-brain-bot.service
```

Вставьте (замените `myuser`):

```ini
[Unit]
Description=d-brain Telegram Bot
After=network.target

[Service]
Type=simple
User=myuser
WorkingDirectory=/home/myuser/projects/agent-second-brain
ExecStart=/home/myuser/.local/bin/uv run python -m d_brain
Restart=always
RestartSec=10
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

Включите и запустите:

```bash
sudo systemctl daemon-reload
sudo systemctl start d-brain-bot
sudo systemctl enable d-brain-bot

# Проверка статуса
sudo systemctl status d-brain-bot
```

---

## Шаг 17: Таймер ежедневной обработки (опционально)

Автоматическая обработка записей в 21:00 ежедневно.

### Редактирование скрипта обработки

```bash
nano ~/projects/agent-second-brain/scripts/process.sh
```

Обновите пути в начале:
```bash
export HOME="/home/myuser"
PROJECT_DIR="/home/myuser/projects/agent-second-brain"
```

Сделайте исполняемым:
```bash
chmod +x ~/projects/agent-second-brain/scripts/process.sh
```

### Создание таймера

```bash
sudo nano /etc/systemd/system/d-brain-process.timer
```

```ini
[Unit]
Description=Запуск d-brain обработки ежедневно в 21:00

[Timer]
OnCalendar=*-*-* 21:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

### Создание сервиса

```bash
sudo nano /etc/systemd/system/d-brain-process.service
```

```ini
[Unit]
Description=d-brain Ежедневная обработка

[Service]
Type=oneshot
User=myuser
WorkingDirectory=/home/myuser/projects/agent-second-brain
ExecStart=/home/myuser/projects/agent-second-brain/scripts/process.sh
Environment=PYTHONUNBUFFERED=1
```

### Включение

```bash
sudo systemctl daemon-reload
sudo systemctl enable d-brain-process.timer
sudo systemctl start d-brain-process.timer

# Проверка таймера
sudo systemctl list-timers | grep d-brain
```

---

## Шаг 18: Настройка Git

```bash
cd ~/projects/agent-second-brain

git config user.email "your@email.com"
git config user.name "Your Name"
```

### Создание собственного репозитория

1. GitHub → "+" → "New repository"
2. Имя: `my-second-brain`
3. Оставьте пустым (без README)
4. Создайте

### Смена remote

```bash
git remote set-url origin https://github.com/YOUR_USERNAME/my-second-brain.git
git remote -v
git push -u origin main
```

Если попросит пароль, используйте Personal Access Token:
- GitHub → Settings → Developer settings → Personal access tokens

---

## Полезные команды

```bash
# Статус бота
sudo systemctl status d-brain-bot

# Перезапуск бота
sudo systemctl restart d-brain-bot

# Остановка бота
sudo systemctl stop d-brain-bot

# Логи в реальном времени
sudo journalctl -u d-brain-bot -f

# Последние 100 строк логов
sudo journalctl -u d-brain-bot -n 100

# Все сервисы d-brain
sudo systemctl status 'd-brain-*'

# Список таймеров
sudo systemctl list-timers

# Ручная обработка
cd ~/projects/agent-second-brain
./scripts/process.sh

# Обновление кода
cd ~/projects/agent-second-brain
git pull
uv sync
sudo systemctl restart d-brain-bot
```

---

## Устранение неполадок

### Бот не отвечает

```bash
sudo systemctl status d-brain-bot
sudo journalctl -u d-brain-bot -n 100
cat ~/projects/agent-second-brain/.env | grep TELEGRAM_BOT_TOKEN
sudo systemctl restart d-brain-bot
```

### Голосовые не транскрибируются

```bash
cat ~/projects/agent-second-brain/.env | grep DEEPGRAM
sudo journalctl -u d-brain-bot | grep -i error
```

### Ошибки обработки

```bash
claude --version
claude auth status
claude auth login  # если нужно
```

### Todoist не работает

```bash
cat ~/projects/agent-second-brain/.env | grep TODOIST
mcp-cli call todoist find-tasks-by-date '{"startDate": "today"}'
```

### Ошибки прав доступа

```bash
sudo chown -R myuser:myuser ~/projects/agent-second-brain
chmod -R 755 ~/projects/agent-second-brain
```

### Git push не работает

```bash
git remote -v
git status
git config --global credential.helper store
git push
```

---

## Синхронизация с локальным компьютером

См. основной [README](../README.md) для опций синхронизации Obsidian.

---

## Советы по безопасности

- Используйте SSH-ключи вместо паролей
- Поддерживайте систему в актуальном состоянии: `sudo apt update && sudo apt upgrade`
- `.env` в `.gitignore` — никогда не коммитьте токены
- Рассмотрите настройку firewall: `sudo ufw enable`
