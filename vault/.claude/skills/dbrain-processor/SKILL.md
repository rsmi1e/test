---
name: second-brain-processor
description: Personal assistant for processing daily voice/text entries from Telegram. Classifies content, creates tasks in Obsidian vault, saves thoughts with wiki-links, generates HTML reports. Triggers on /process command or daily 21:00 cron.
---

# Second Brain Processor

Process daily entries → tasks (Obsidian) + thoughts (Obsidian) + HTML report (Telegram).

## CRITICAL: Output Format

**ALWAYS return RAW HTML. No exceptions. No markdown. Ever.**

Your final output goes directly to Telegram with `parse_mode=HTML`.

Rules:
1. ALWAYS return HTML report — even if entries already processed
2. ALWAYS use the template below — no free-form text
3. NEVER use markdown syntax (**, ##, ```, -)
4. NEVER explain what you did in plain text — put it in HTML report

WRONG:
```html
<b>Title</b>
```

CORRECT:
<b>Title</b>

## Task Management — Obsidian Vault

Задачи хранятся в `vault/tasks.md` как markdown чекбоксы.

### Создание задачи
Добавь строку в `vault/tasks.md`:
```
- [ ] Название задачи 📅 YYYY-MM-DD ⏫
```

### Приоритеты (совместимо с Obsidian Tasks plugin)
- ⏫ — p1 (критический, дедлайн клиента)
- 🔼 — p2 (важный, ONE Big Thing)
- 🔽 — p3 (обычный)
- без эмодзи — p4 (низкий)

### Завершение задачи
Замени `[ ]` на `[x]`:
```
- [x] Название задачи 📅 2026-02-01 ⏫ ✅ 2026-02-01
```

### Проверка дубликатов
Перед созданием задачи прочитай `vault/tasks.md` и проверь нет ли похожей.

### Проверка загрузки
Посчитай количество незавершённых `- [ ]` задач с датами на каждый день недели.
Если на целевой день 3+ задач — сдвинь на ближайший свободный день.

## Processing Flow

1. Load context — Read goals/3-weekly.md (ONE Big Thing), goals/2-monthly.md
2. Check workload — count tasks per day in vault/tasks.md
3. Read daily — daily/YYYY-MM-DD.md
4. Process entries — Classify → task or thought
5. Build links — Connect notes with [[wiki-links]]
6. Generate HTML report — RAW HTML for Telegram

## Entry Format

## HH:MM [type]
Content

Types: [voice], [text], [forward from: Name], [photo]

## Classification

task → vault/tasks.md (see references/tasks.md)
idea/reflection/learning → thoughts/ (see references/classification.md)

## Priority Rules

p1 (⏫) — Client deadline, urgent
p2 (🔼) — Aligns with ONE Big Thing or monthly priority
p3 (🔽) — Aligns with yearly goal
p4 (no emoji) — Operational, no goal alignment

## Thought Categories

💡 idea → thoughts/ideas/
🪞 reflection → thoughts/reflections/
🎯 project → thoughts/projects/
📚 learning → thoughts/learnings/

## HTML Report Template

Output RAW HTML (no markdown, no code blocks):

📊 <b>Обработка за {DATE}</b>

<b>🎯 Текущий фокус:</b>
{ONE_BIG_THING}

<b>📓 Сохранено мыслей:</b> {N}
• {emoji} {title} → {category}/

<b>✅ Создано задач:</b> {M}
• {task} <i>({priority}, {due})</i>

<b>📅 Загрузка на неделю:</b>
Пн: {n} | Вт: {n} | Ср: {n} | Чт: {n} | Пт: {n} | Сб: {n} | Вс: {n}

<b>⚠️ Требует внимания:</b>
• {overdue or stale goals}

<b>🔗 Новые связи:</b>
• [[Note A]] ↔ [[Note B]]

<b>⚡ Топ-3 приоритета:</b>
1. {task}
2. {task}
3. {task}

<b>📈 Прогресс:</b>
• {goal}: {%} {emoji}

---
<i>Обработано за {duration}</i>

## If Already Processed

If all entries have `<!-- ✓ processed -->` marker, return status report:

📊 <b>Статус за {DATE}</b>

<b>🎯 Текущий фокус:</b>
{ONE_BIG_THING}

<b>📅 Загрузка на неделю:</b>
Пн: {n} | Вт: {n} | Ср: {n} | Чт: {n} | Пт: {n} | Сб: {n} | Вс: {n}

<b>⚠️ Требует внимания:</b>
• {overdue count} просроченных
• {today count} на сегодня

<b>⚡ Топ-3 приоритета:</b>
1. {task}
2. {task}
3. {task}

---
<i>Записи уже обработаны ранее</i>

## Allowed HTML Tags

<b> — bold (headers)
<i> — italic (metadata)
<code> — commands, paths
<s> — strikethrough
<u> — underline
<a href="url">text</a> — links

## FORBIDDEN in Output

NO markdown: **, ##, -, *, backticks
NO code blocks (triple backticks)
NO tables
NO unsupported tags: div, span, br, p, table

Max length: 4096 characters.

## References

Read these files as needed:
- references/about.md — User profile, decision filters
- references/classification.md — Entry classification rules
- references/tasks.md — Task creation details
- references/goals.md — Goal alignment logic
- references/links.md — Wiki-links building
- references/rules.md — Mandatory processing rules
- references/report-template.md — Full HTML report spec
