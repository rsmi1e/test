"""Сервис хранилища vault для сохранения записей."""

from datetime import date, datetime
from pathlib import Path


class VaultStorage:
    """Сервис для сохранения записей в Obsidian vault."""

    def __init__(self, vault_path: Path) -> None:
        self.vault_path = Path(vault_path)
        self.daily_path = self.vault_path / "daily"
        self.attachments_path = self.vault_path / "attachments"

    def _ensure_dirs(self) -> None:
        """Убедиться, что необходимые директории существуют."""
        self.daily_path.mkdir(parents=True, exist_ok=True)
        self.attachments_path.mkdir(parents=True, exist_ok=True)

    def get_daily_file(self, day: date) -> Path:
        """Получить путь к ежедневному файлу для указанной даты."""
        self._ensure_dirs()
        return self.daily_path / f"{day.isoformat()}.md"

    def read_daily(self, day: date) -> str:
        """Прочитать содержимое ежедневного файла."""
        file_path = self.get_daily_file(day)
        if not file_path.exists():
            return ""
        return file_path.read_text(encoding="utf-8")

    def append_to_daily(
        self,
        text: str,
        timestamp: datetime,
        msg_type: str,
    ) -> None:
        """Добавить запись в ежедневный файл.

        Args:
            text: Контент для добавления
            timestamp: Временная метка записи
            msg_type: Маркер типа: [voice], [text], [photo], [forward from: Name]
        """
        self._ensure_dirs()
        file_path = self.get_daily_file(timestamp.date())

        time_str = timestamp.strftime("%H:%M")
        entry = f"\n## {time_str} {msg_type}\n{text}\n"

        with file_path.open("a", encoding="utf-8") as f:
            f.write(entry)

    def get_attachments_dir(self, day: date) -> Path:
        """Получить директорию вложений для указанной даты."""
        dir_path = self.attachments_path / day.isoformat()
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path

    def save_attachment(
        self,
        data: bytes,
        day: date,
        timestamp: datetime,
        extension: str = "jpg",
    ) -> str:
        """Сохранить вложение и вернуть относительный путь для Obsidian-встраивания.

        Args:
            data: Байты файла
            day: Дата для организации
            timestamp: Временная метка для имени файла
            extension: Расширение файла

        Returns:
            Относительный путь для Obsidian-встраивания: attachments/YYYY-MM-DD/img-HHMMSS.ext
        """
        dir_path = self.get_attachments_dir(day)
        time_str = timestamp.strftime("%H%M%S")
        filename = f"img-{time_str}.{extension}"
        file_path = dir_path / filename

        file_path.write_bytes(data)

        return f"attachments/{day.isoformat()}/{filename}"
