"""Инициализация и polling Telegram-бота."""

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Update

from d_brain.config import Settings

logger = logging.getLogger(__name__)


def create_bot(settings: Settings) -> Bot:
    """Создать и настроить Telegram-бота."""
    return Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher() -> Dispatcher:
    """Создать и настроить диспетчер с роутерами."""
    from d_brain.bot.handlers import buttons, commands, do, forward, photo, process, text, voice, weekly

    # Используем memory storage для FSM (требуется для состояния команды /do)
    dp = Dispatcher(storage=MemoryStorage())

    # Регистрируем роутеры - ПОРЯДОК ВАЖЕН
    dp.include_router(commands.router)
    dp.include_router(process.router)
    dp.include_router(weekly.router)
    dp.include_router(do.router)  # До voice/text для перехвата состояния FSM
    dp.include_router(buttons.router)  # Кнопки reply-клавиатуры
    dp.include_router(voice.router)
    dp.include_router(photo.router)
    dp.include_router(forward.router)
    dp.include_router(text.router)  # Должен быть последним (перехватывает весь текст)
    return dp


MiddlewareHandler = Callable[[Update, dict[str, Any]], Awaitable[Any]]
MiddlewareType = Callable[[MiddlewareHandler, Update, dict[str, Any]], Awaitable[Any]]


def create_auth_middleware(settings: Settings) -> MiddlewareType:
    """Создать middleware для проверки авторизации пользователя."""

    async def auth_middleware(
        handler: Callable[[Update, dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: dict[str, Any],
    ) -> Any:
        # Если явно разрешено всем пользователям, пропускаем проверку
        if settings.allow_all_users:
            return await handler(event, data)

        user = None
        if event.message:
            user = event.message.from_user
        elif event.callback_query:
            user = event.callback_query.from_user

        # Если нет разрешённых пользователей и allow_all_users=False -> запрещаем всем
        if not settings.allowed_user_ids:
            logger.warning("Access denied: no allowed_user_ids configured and allow_all_users is False")
            return None

        # Проверяем, есть ли пользователь в списке разрешённых
        if user and user.id not in settings.allowed_user_ids:
            logger.warning("Unauthorized access attempt from user %s", user.id)
            return None

        return await handler(event, data)

    return auth_middleware


async def run_bot(settings: Settings) -> None:
    """Запустить бота с polling."""
    bot = create_bot(settings)
    dp = create_dispatcher()

    # Всегда добавляем auth middleware для безопасности (обрабатывает allow_all_users внутри)
    dp.update.middleware(create_auth_middleware(settings))

    logger.info("Starting bot polling...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()
