#!/usr/bin/env python3
"""
Построитель ссылок для Obsidian Vault

Предлагает и добавляет wiki-ссылки на основе анализа содержимого.
Запуск: uv run add_links.py [vault_path] [--dry-run]
"""

import re
import sys
from pathlib import Path
from collections import defaultdict


def extract_existing_links(content: str) -> set[str]:
    """Извлечь существующие [[wiki-ссылки]] из содержимого."""
    pattern = r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]'
    return set(re.findall(pattern, content))


def find_mentions(content: str, note_titles: set[str]) -> list[tuple[str, int]]:
    """Найти упоминания названий заметок в содержимом без существующих ссылок."""
    existing = extract_existing_links(content)
    mentions = []

    for title in note_titles:
        if title in existing:
            continue
        if len(title) < 3:  # Пропускаем очень короткие названия
            continue

        # Регистронезависимый поиск названия
        pattern = rf'\b{re.escape(title)}\b'
        for match in re.finditer(pattern, content, re.IGNORECASE):
            mentions.append((title, match.start()))

    return mentions


def suggest_moc_links(note_path: Path, moc_mapping: dict[str, str]) -> list[str]:
    """Предложить ссылки на MOC на основе домена/тегов."""
    suggestions = []
    domain = note_path.parts[0] if len(note_path.parts) > 1 else None

    if domain and domain in moc_mapping:
        suggestions.append(moc_mapping[domain])

    return suggestions


def build_moc_mapping(vault_path: Path) -> dict[str, str]:
    """Построить маппинг от доменов к их MOC-файлам."""
    mapping = {}
    moc_dir = vault_path / "MOC"

    if moc_dir.exists():
        for moc_file in moc_dir.glob("*.md"):
            moc_name = moc_file.stem
            # Маппинг распространённых паттернов доменов
            domain_patterns = {
                "ideas": "thoughts",
                "learnings": "thoughts",
                "reflections": "thoughts",
                "projects": "projects",
                "goals": "goals",
            }
            for pattern, domain in domain_patterns.items():
                if pattern.lower() in moc_name.lower():
                    mapping[domain] = moc_name

    return mapping


def analyze_and_suggest(vault_path: Path) -> dict:
    """Проанализировать vault и предложить новые ссылки."""
    suggestions: dict[str, list[dict]] = defaultdict(list)

    # Собираем все названия заметок
    md_files = list(vault_path.rglob("*.md"))
    md_files = [
        f for f in md_files
        if not any(part.startswith('.') for part in f.relative_to(vault_path).parts)
    ]

    note_titles = {f.stem for f in md_files}
    moc_mapping = build_moc_mapping(vault_path)

    for md_file in md_files:
        rel_path = md_file.relative_to(vault_path)
        title = md_file.stem
        content = md_file.read_text(encoding="utf-8", errors="ignore")

        # Находим несвязанные упоминания
        mentions = find_mentions(content, note_titles - {title})
        for mentioned_title, position in mentions:
            suggestions[title].append({
                "type": "mention",
                "target": mentioned_title,
                "position": position,
                "reason": f"'{mentioned_title}' mentioned but not linked",
            })

        # Предлагаем ссылки на MOC для осиротевших заметок
        existing_links = extract_existing_links(content)
        moc_suggestions = suggest_moc_links(rel_path, moc_mapping)
        for moc in moc_suggestions:
            if moc not in existing_links:
                suggestions[title].append({
                    "type": "moc",
                    "target": moc,
                    "reason": f"Should link to [[{moc}]] MOC",
                })

    return dict(suggestions)


def apply_link(file_path: Path, target: str, dry_run: bool = True) -> bool:
    """Добавить ссылку в раздел связанных заметок."""
    content = file_path.read_text(encoding="utf-8")

    # Проверяем, существует ли ссылка
    if f"[[{target}]]" in content:
        return False

    # Найти или создать раздел "Related"
    related_pattern = r'^## Related\s*$'
    match = re.search(related_pattern, content, re.MULTILINE)

    if match:
        # Добавляем в существующий раздел Related
        insert_pos = match.end()
        new_content = content[:insert_pos] + f"\n- [[{target}]]" + content[insert_pos:]
    else:
        # Добавляем раздел Related в конец
        new_content = content.rstrip() + f"\n\n## Related\n\n- [[{target}]]\n"

    if dry_run:
        print(f"[DRY RUN] Would add [[{target}]] to {file_path.name}")
        return True

    file_path.write_text(new_content, encoding="utf-8")
    print(f"Added [[{target}]] to {file_path.name}")
    return True


def format_suggestions(suggestions: dict) -> str:
    """Форматировать предложения как читаемый отчёт."""
    if not suggestions:
        return "No link suggestions found. Vault is well-connected!"

    lines = [
        "# Link Suggestions",
        "",
        f"Found suggestions for {len(suggestions)} notes:",
        "",
    ]

    for note, items in sorted(suggestions.items()):
        lines.append(f"## [[{note}]]")
        for item in items:
            lines.append(f"- {item['type'].upper()}: Link to [[{item['target']}]]")
            lines.append(f"  - Reason: {item['reason']}")
        lines.append("")

    return "\n".join(lines)


def format_html(suggestions: dict) -> str:
    """Форматировать предложения как Telegram HTML."""
    if not suggestions:
        return "✅ <b>No link suggestions</b>\n\nVault is well-connected!"

    total = sum(len(v) for v in suggestions.values())

    lines = [
        f"🔗 <b>Link Suggestions</b>",
        "",
        f"<b>Found:</b> {total} suggestions for {len(suggestions)} notes",
        "",
    ]

    # Показываем топ-10 предложений
    count = 0
    for note, items in sorted(suggestions.items(), key=lambda x: -len(x[1])):
        if count >= 10:
            remaining = total - count
            lines.append(f"\n<i>... and {remaining} more suggestions</i>")
            break
        for item in items:
            lines.append(f"• [[{note}]] → [[{item['target']}]]")
            count += 1
            if count >= 10:
                break

    return "\n".join(lines)


def main():
    dry_run = "--dry-run" in sys.argv or "-n" in sys.argv
    apply_mode = "--apply" in sys.argv

    # Получаем путь к vault
    vault_path = None
    for arg in sys.argv[1:]:
        if not arg.startswith("-"):
            vault_path = Path(arg)
            break

    if vault_path is None:
        # По умолчанию: предполагаем, что скрипт в vault/.claude/skills/graph-builder/scripts/
        vault_path = Path(__file__).parent.parent.parent.parent.parent

    if not vault_path.exists():
        print(f"Error: Vault path not found: {vault_path}", file=sys.stderr)
        sys.exit(1)

    suggestions = analyze_and_suggest(vault_path)

    if apply_mode:
        # Применяем все предложения
        applied = 0
        for note, items in suggestions.items():
            note_path = vault_path / f"{note}.md"
            # Пытаемся найти реальный файл
            matches = list(vault_path.rglob(f"{note}.md"))
            matches = [m for m in matches if not str(m).startswith('.')]

            if matches:
                note_path = matches[0]
                for item in items:
                    if apply_link(note_path, item["target"], dry_run):
                        applied += 1

        print(f"\n{'[DRY RUN] Would apply' if dry_run else 'Applied'} {applied} links")
    else:
        # Просто отчёт
        if "--html" in sys.argv:
            print(format_html(suggestions))
        elif "--json" in sys.argv:
            import json
            print(json.dumps(suggestions, indent=2))
        else:
            print(format_suggestions(suggestions))


if __name__ == "__main__":
    main()
