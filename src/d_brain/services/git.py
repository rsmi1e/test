"""Сервис автоматизации Git для vault."""

import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


class VaultGit:
    """Сервис для Git-операций над vault."""

    def __init__(self, vault_path: Path) -> None:
        self.vault_path = Path(vault_path)

    def _run_git(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Выполнить git-команду в директории vault."""
        return subprocess.run(
            ["git", *args],
            cwd=self.vault_path,
            capture_output=True,
            text=True,
            check=False,
        )

    def get_status(self) -> str:
        """Получить git status."""
        result = self._run_git("status", "--porcelain")
        return result.stdout

    def has_changes(self) -> bool:
        """Проверить наличие незакоммиченных изменений."""
        return bool(self.get_status().strip())

    def commit_changes(self, message: str) -> bool:
        """Добавить все изменения в stage и закоммитить.

        Args:
            message: Сообщение коммита

        Returns:
            True если коммит создан, False иначе
        """
        if not self.has_changes():
            logger.info("No changes to commit")
            return False

        # Добавляем все изменения в stage
        add_result = self._run_git("add", "-A")
        if add_result.returncode != 0:
            logger.error("Git add failed: %s", add_result.stderr)
            return False

        # Коммитим
        commit_result = self._run_git("commit", "-m", message)
        if commit_result.returncode != 0:
            logger.error("Git commit failed: %s", commit_result.stderr)
            return False

        logger.info("Committed: %s", message)
        return True

    def push(self) -> bool:
        """Запушить в remote.

        Returns:
            True если push успешен
        """
        result = self._run_git("push")
        if result.returncode != 0:
            logger.error("Git push failed: %s", result.stderr)
            return False

        logger.info("Pushed to remote")
        return True

    def commit_and_push(self, message: str) -> bool:
        """Закоммитить все изменения и запушить.

        Args:
            message: Сообщение коммита

        Returns:
            True если успешно
        """
        if self.commit_changes(message):
            return self.push()
        return True  # Отсутствие изменений - не ошибка
