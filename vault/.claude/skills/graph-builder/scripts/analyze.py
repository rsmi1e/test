#!/usr/bin/env python3
"""
Анализатор графа для Obsidian Vault

Анализирует структуру wiki-ссылок и генерирует статистику.
Запуск: uv run analyze.py [vault_path]
"""

import re
import sys
from collections import defaultdict
from pathlib import Path


def extract_links(content: str) -> list[str]:
    """Извлечь [[wiki-ссылки]] из содержимого."""
    pattern = r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]'
    return re.findall(pattern, content)


def get_note_title(path: Path) -> str:
    """Получить название заметки из имени файла."""
    return path.stem


def analyze_vault(vault_path: Path) -> dict:
    """Проанализировать структуру ссылок vault."""
    notes: dict[str, dict] = {}
    links_from: dict[str, set] = defaultdict(set)  # заметка -> набор связанных заметок
    links_to: dict[str, set] = defaultdict(set)    # заметка -> набор заметок, ссылающихся на неё

    # Собираем все markdown-файлы
    md_files = list(vault_path.rglob("*.md"))

    # Пропускаем скрытые директории и .claude
    md_files = [
        f for f in md_files
        if not any(part.startswith('.') for part in f.relative_to(vault_path).parts)
    ]

    # Строим индекс заметок
    for md_file in md_files:
        rel_path = md_file.relative_to(vault_path)
        title = get_note_title(md_file)
        domain = str(rel_path.parts[0]) if len(rel_path.parts) > 1 else "root"

        notes[title] = {
            "path": str(rel_path),
            "domain": domain,
            "size": md_file.stat().st_size,
        }

    # Анализируем ссылки
    for md_file in md_files:
        title = get_note_title(md_file)
        content = md_file.read_text(encoding="utf-8", errors="ignore")

        for link in extract_links(content):
            # Обрабатываем ссылки с путями типа [[folder/note]]
            link_title = link.split("/")[-1] if "/" in link else link

            links_from[title].add(link_title)
            links_to[link_title].add(title)

    # Вычисляем статистику
    orphans = []
    for title, info in notes.items():
        incoming = len(links_to.get(title, set()))
        outgoing = len(links_from.get(title, set()))
        info["incoming"] = incoming
        info["outgoing"] = outgoing
        info["total_links"] = incoming + outgoing

        # Сирота: нет входящих И нет исходящих ссылок
        # Исключаем MOC и файлы корневого уровня из определения сирот
        if incoming == 0 and outgoing == 0:
            if info["domain"] not in ("MOC", "root"):
                orphans.append(title)

    # Статистика по доменам
    domain_stats: dict[str, dict] = defaultdict(lambda: {"count": 0, "links": 0})
    for title, info in notes.items():
        domain = info["domain"]
        domain_stats[domain]["count"] += 1
        domain_stats[domain]["links"] += info["total_links"]

    for domain in domain_stats:
        count = domain_stats[domain]["count"]
        if count > 0:
            domain_stats[domain]["avg_links"] = domain_stats[domain]["links"] / count

    # Самые связанные заметки
    most_connected = sorted(
        notes.items(),
        key=lambda x: x[1]["total_links"],
        reverse=True
    )[:10]

    return {
        "total_notes": len(notes),
        "total_links": sum(len(v) for v in links_from.values()),
        "orphans": orphans,
        "orphan_count": len(orphans),
        "domain_stats": dict(domain_stats),
        "most_connected": [(t, n["total_links"]) for t, n in most_connected],
        "notes": notes,
        "links_from": {k: list(v) for k, v in links_from.items()},
        "links_to": {k: list(v) for k, v in links_to.items()},
    }


def format_report(stats: dict) -> str:
    """Форматировать анализ как читаемый отчёт."""
    lines = [
        "# Vault Graph Analysis",
        "",
        "## Overview",
        "",
        f"- **Total notes:** {stats['total_notes']}",
        f"- **Total links:** {stats['total_links']}",
        f"- **Orphan notes:** {stats['orphan_count']}",
        "",
    ]

    # Most connected
    if stats["most_connected"]:
        lines.append("## Most Connected Notes")
        lines.append("")
        for title, count in stats["most_connected"][:5]:
            lines.append(f"- [[{title}]] ({count} links)")
        lines.append("")

    # Статистика доменов
    lines.append("## Domain Statistics")
    lines.append("")
    lines.append("| Domain | Notes | Avg Links |")
    lines.append("|--------|-------|-----------|")
    for domain, data in sorted(stats["domain_stats"].items()):
        avg = data.get("avg_links", 0)
        lines.append(f"| {domain}/ | {data['count']} | {avg:.1f} |")
    lines.append("")

    # Сироты
    if stats["orphans"]:
        lines.append("## Orphan Notes (need links)")
        lines.append("")
        for title in stats["orphans"][:20]:
            note = stats["notes"][title]
            lines.append(f"- [[{title}]] ({note['domain']}/)")
        if len(stats["orphans"]) > 20:
            lines.append(f"- ... and {len(stats['orphans']) - 20} more")
        lines.append("")

    return "\n".join(lines)


def format_html(stats: dict) -> str:
    """Форматировать анализ как Telegram HTML."""
    orphan_count = stats["orphan_count"]
    orphan_emoji = "⚠️" if orphan_count > 10 else "✅"

    lines = [
        f"📊 <b>Vault Graph Analysis</b>",
        "",
        f"<b>📝 Total notes:</b> {stats['total_notes']}",
        f"<b>🔗 Total links:</b> {stats['total_links']}",
        f"<b>{orphan_emoji} Orphan notes:</b> {orphan_count}",
        "",
    ]

    # Самые связанные
    if stats["most_connected"]:
        lines.append("<b>🏆 Самые связанные:</b>")
        for title, count in stats["most_connected"][:3]:
            lines.append(f"• [[{title}]] ({count})")
        lines.append("")

    # Слабейший домен
    weakest = min(
        stats["domain_stats"].items(),
        key=lambda x: x[1].get("avg_links", 0)
    )
    lines.append(f"<b>⚡ Weakest domain:</b> {weakest[0]}/ (avg {weakest[1].get('avg_links', 0):.1f} links)")

    # Превью сирот
    if stats["orphans"]:
        lines.append("")
        lines.append("<b>📋 Sample orphans:</b>")
        for title in stats["orphans"][:5]:
            lines.append(f"• {title}")

    return "\n".join(lines)


def main():
    if len(sys.argv) > 1:
        vault_path = Path(sys.argv[1])
    else:
        # По умолчанию: предполагаем, что скрипт в vault/.claude/skills/graph-builder/scripts/
        vault_path = Path(__file__).parent.parent.parent.parent.parent

    if not vault_path.exists():
        print(f"Error: Vault path not found: {vault_path}", file=sys.stderr)
        sys.exit(1)

    stats = analyze_vault(vault_path)

    # Формат вывода на основе аргументов
    if "--html" in sys.argv:
        print(format_html(stats))
    elif "--json" in sys.argv:
        import json
        print(json.dumps(stats, indent=2))
    else:
        print(format_report(stats))


if __name__ == "__main__":
    main()
