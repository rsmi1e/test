"""Форматтеры отчётов для сообщений Telegram."""

import html
import re
from typing import Any


# Разрешённые HTML-теги в Telegram
ALLOWED_TAGS = {"b", "i", "code", "pre", "a", "s", "u"}


def sanitize_telegram_html(text: str) -> str:
    """Очистить HTML для Telegram, сохранив только разрешённые теги.

    Telegram поддерживает: <b>, <i>, <code>, <pre>, <a>, <s>, <u>

    Args:
        text: Сырой HTML-текст от Claude

    Returns:
        Очищенный HTML, безопасный для Telegram
    """
    if not text:
        return ""

    # Сначала экранируем все сырые < >, которые не являются частью тегов
    # Этот regex сопоставляет < или >, не следующие за/перед паттернами тегов
    result = []
    i = 0
    while i < len(text):
        if text[i] == "<":
            # Проверяем, похоже ли это на валидный тег
            tag_match = re.match(r"</?([a-zA-Z]+)(?:\s[^>]*)?>", text[i:])
            if tag_match:
                tag_name = tag_match.group(1).lower()
                if tag_name in ALLOWED_TAGS:
                    # Сохраняем разрешённый тег
                    result.append(tag_match.group(0))
                    i += len(tag_match.group(0))
                    continue
                else:
                    # Экранируем запрещённый тег
                    result.append("&lt;")
                    i += 1
                    continue
            else:
                # Не валидный паттерн тега, экранируем
                result.append("&lt;")
                i += 1
                continue
        elif text[i] == ">":
            # Одиночный > должен быть экранирован
            result.append("&gt;")
            i += 1
        elif text[i] == "&":
            # Проверяем, уже ли экранировано
            entity_match = re.match(r"&(amp|lt|gt|quot|#\d+|#x[0-9a-fA-F]+);", text[i:])
            if entity_match:
                result.append(entity_match.group(0))
                i += len(entity_match.group(0))
            else:
                result.append("&amp;")
                i += 1
        else:
            result.append(text[i])
            i += 1

    return "".join(result)


def validate_telegram_html(text: str) -> bool:
    """Проверить, что HTML-теги правильно закрыты.

    Args:
        text: HTML-текст для проверки

    Returns:
        True если валидно, False иначе
    """
    tag_stack = []
    tag_pattern = re.compile(r"<(/?)([a-zA-Z]+)(?:\s[^>]*)?>")

    for match in tag_pattern.finditer(text):
        is_closing = match.group(1) == "/"
        tag_name = match.group(2).lower()

        if tag_name not in ALLOWED_TAGS:
            continue

        if is_closing:
            if not tag_stack or tag_stack[-1] != tag_name:
                return False
            tag_stack.pop()
        else:
            tag_stack.append(tag_name)

    return len(tag_stack) == 0


def truncate_html(text: str, max_length: int = 4096) -> str:
    """Обрезать HTML-текст, сохраняя баланс тегов.

    Args:
        text: HTML-текст
        max_length: Максимальная длина (лимит Telegram - 4096)

    Returns:
        Обрезанный текст со сбалансированными тегами
    """
    if len(text) <= max_length:
        return text

    # Находим безопасную точку обрезки
    cut_point = max_length - 50  # Оставляем место для закрывающих тегов и многоточия

    # Не обрезаем посередине тега
    last_open = text.rfind("<", 0, cut_point)
    last_close = text.rfind(">", 0, cut_point)

    if last_open > last_close:
        # Мы посередине тега, обрезаем перед ним
        cut_point = last_open

    truncated = text[:cut_point]

    # Закрываем все открытые теги
    tag_pattern = re.compile(r"<(/?)([a-zA-Z]+)(?:\s[^>]*)?>")
    open_tags = []

    for match in tag_pattern.finditer(truncated):
        is_closing = match.group(1) == "/"
        tag_name = match.group(2).lower()

        if tag_name not in ALLOWED_TAGS:
            continue

        if is_closing and open_tags and open_tags[-1] == tag_name:
            open_tags.pop()
        elif not is_closing:
            open_tags.append(tag_name)

    # Добавляем закрывающие теги в обратном порядке
    closing_tags = "".join(f"</{tag}>" for tag in reversed(open_tags))

    return truncated + "..." + closing_tags


def format_process_report(report: dict[str, Any]) -> str:
    """Форматировать отчёт обработки для Telegram HTML.

    Ожидается, что отчёт от Claude в формате HTML.
    Мы очищаем его, чтобы использовались только теги, безопасные для Telegram.

    Args:
        report: Отчёт обработки от ClaudeProcessor

    Returns:
        Форматированное HTML-сообщение для Telegram
    """
    if "error" in report:
        error_msg = html.escape(str(report["error"]))
        return f"❌ <b>Ошибка:</b> {error_msg}"

    if "report" in report:
        raw_report = report["report"]

        # Очищаем HTML, сохраняя разрешённые теги
        sanitized = sanitize_telegram_html(raw_report)

        # Проверяем баланс тегов
        if not validate_telegram_html(sanitized):
            # Возвращаемся к простому тексту, если теги сломаны
            return html.escape(raw_report)

        # Обрезаем, если слишком длинное
        return truncate_html(sanitized, max_length=4096)

    return "✅ <b>Обработка завершена</b>"


def format_error(error: str) -> str:
    """Форматировать сообщение об ошибке для Telegram.

    Args:
        error: Сообщение об ошибке

    Returns:
        Форматированное HTML-сообщение об ошибке
    """
    return f"❌ <b>Ошибка:</b> {html.escape(error)}"


def format_empty_daily() -> str:
    """Форматировать сообщение для пустого ежедневного файла.

    Returns:
        Форматированное HTML-сообщение
    """
    return (
        "📭 <b>Нет записей для обработки</b>\n\n"
        "<i>Добавьте голосовые сообщения или текст в течение дня</i>"
    )
