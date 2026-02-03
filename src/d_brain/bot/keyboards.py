"""Reply-клавиатуры для Telegram-бота."""

from aiogram.types import ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Главная reply-клавиатура с основными командами."""
    builder = ReplyKeyboardBuilder()
    # Первый ряд: основные команды
    builder.button(text="📊 Статус")
    builder.button(text="⚙️ Обработать")
    builder.button(text="📅 Неделя")
    # Второй ряд: дополнительные
    builder.button(text="✨ Запрос")
    builder.button(text="❓ Помощь")
    builder.adjust(3, 2)  # 3 in first row, 2 in second
    return builder.as_markup(resize_keyboard=True, is_persistent=True)
