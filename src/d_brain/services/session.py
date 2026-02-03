"""JSONL-хранилище сессий для сохранения всех взаимодействий."""

import json
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any


@dataclass
class SessionEntry:
    """Одна запись сессии."""

    timestamp: str
    type: str  # voice, text, photo, forward, command (голос, текст, фото, пересланное, команда)
    content: str
    metadata: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Преобразовать в словарь для JSON-сериализации."""
        return {k: v for k, v in asdict(self).items() if v is not None}


class SessionStorage:
    """JSONL-хранилище сессий с надёжностью append-only.

    Сохраняет все взаимодействия в ежедневные JSONL-файлы для
    последующего анализа и извлечения контекста.
    """

    def __init__(self, vault_path: Path) -> None:
        self.vault_path = Path(vault_path)
        self.sessions_path = self.vault_path / "sessions"

    def _ensure_dirs(self) -> None:
        """Убедиться, что директория сессий существует."""
        self.sessions_path.mkdir(parents=True, exist_ok=True)

    def _get_session_file(self, day: date) -> Path:
        """Получить путь к файлу сессии для указанной даты."""
        self._ensure_dirs()
        return self.sessions_path / f"{day.isoformat()}.jsonl"

    def append(
        self,
        entry_type: str,
        content: str,
        timestamp: datetime | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Добавить запись в файл сессии.

        Args:
            entry_type: Тип записи (voice, text, photo, forward, command)
            content: Содержимое записи
            timestamp: Временная метка записи (по умолчанию - текущее время)
            metadata: Опциональный словарь метаданных
        """
        if timestamp is None:
            timestamp = datetime.now()

        entry = SessionEntry(
            timestamp=timestamp.isoformat(),
            type=entry_type,
            content=content,
            metadata=metadata,
        )

        file_path = self._get_session_file(timestamp.date())
        with file_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry.to_dict(), ensure_ascii=False) + "\n")

    def get_today(self) -> list[SessionEntry]:
        """Получить все записи за сегодня."""
        return self.get_day(date.today())

    def get_day(self, day: date) -> list[SessionEntry]:
        """Получить все записи за конкретный день."""
        file_path = self._get_session_file(day)
        if not file_path.exists():
            return []

        entries = []
        with file_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    data = json.loads(line)
                    entries.append(
                        SessionEntry(
                            timestamp=data["timestamp"],
                            type=data["type"],
                            content=data["content"],
                            metadata=data.get("metadata"),
                        )
                    )
        return entries

    def get_recent(self, days: int = 7) -> list[SessionEntry]:
        """Получить записи за последние N дней.

        Args:
            days: Количество дней назад (по умолчанию 7)

        Returns:
            Список записей, отсортированный по времени (сначала старые)
        """
        from datetime import timedelta

        entries = []
        today = date.today()

        for i in range(days):
            day = today - timedelta(days=i)
            entries.extend(self.get_day(day))

        # Сортировка по времени (сначала старые)
        entries.sort(key=lambda e: e.timestamp)
        return entries

    def get_stats(self) -> dict[str, Any]:
        """Получить статистику по сохранённым сессиям.

        Returns:
            Словарь со статистикой: total_entries, by_type, by_day, date_range
        """
        stats: dict[str, Any] = {
            "total_entries": 0,
            "by_type": {},
            "by_day": {},
            "date_range": {"first": None, "last": None},
        }

        if not self.sessions_path.exists():
            return stats

        session_files = sorted(self.sessions_path.glob("*.jsonl"))
        if not session_files:
            return stats

        # Извлекаем первую и последнюю даты из имён файлов
        stats["date_range"]["first"] = session_files[0].stem
        stats["date_range"]["last"] = session_files[-1].stem

        for file_path in session_files:
            day = file_path.stem
            day_count = 0

            with file_path.open("r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        data = json.loads(line)
                        entry_type = data.get("type", "unknown")

                        stats["total_entries"] += 1
                        day_count += 1
                        stats["by_type"][entry_type] = (
                            stats["by_type"].get(entry_type, 0) + 1
                        )

            stats["by_day"][day] = day_count

        return stats
