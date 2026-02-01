# Obsidian Task Management

Задачи хранятся в `vault/tasks.md` как markdown чекбоксы.
Формат совместим с плагином Obsidian Tasks.

## Task Format

```
- [ ] Название задачи 📅 YYYY-MM-DD ⏫
```

### Компоненты
- `- [ ]` — незавершённая задача
- `- [x]` — завершённая задача
- `📅 YYYY-MM-DD` — дата выполнения (обязательно)
- `⏫` / `🔼` / `🔽` — приоритет (опционально)
- `✅ YYYY-MM-DD` — дата завершения (при закрытии)

---

## Pre-Creation Checklist

### 1. Check Workload (REQUIRED)

Прочитай `vault/tasks.md`, посчитай незавершённые `- [ ]` задачи по дням:

```
Пн: 2 задачи
Вт: 4 задачи  ← перегрузка
Ср: 1 задача
Чт: 3 задачи  ← на пределе
Пт: 2 задачи
Сб: 0 задач
Вс: 0 задач
```

### 2. Check Duplicates (REQUIRED)

Прочитай `vault/tasks.md` и проверь нет ли похожей задачи.
Если есть — не создавай, отметь как дубликат.

---

## Priority by Domain

Based on user's work context (see [ABOUT.md](ABOUT.md)):

| Domain | Default Priority | Emoji |
|--------|-----------------|-------|
| Client Work | p1-p2 | ⏫/🔼 |
| Agency Ops (urgent) | p2 | 🔼 |
| Agency Ops (regular) | p3 | 🔽 |
| Content (with deadline) | p2-p3 | 🔼/🔽 |
| Product/R&D | p4 | — |
| AI & Tech | p4 | — |

### Priority Keywords

| Keywords in text | Priority | Emoji |
|-----------------|----------|-------|
| срочно, критично, дедлайн клиента | p1 | ⏫ |
| важно, приоритет, до конца недели | p2 | 🔼 |
| нужно, надо, не забыть | p3 | 🔽 |
| (strategic, R&D, long-term) | p4 | — |

### Apply Decision Filters for Priority Boost

If entry matches 2+ filters → boost priority by 1 level:
- Это масштабируется?
- Это можно автоматизировать?
- Это усиливает экспертизу/бренд?
- Это приближает к продукту/SaaS?

---

## Date Mapping

| Context | Date |
|---------|------|
| **Client deadline** | exact date |
| **Urgent ops** | today / tomorrow |
| **This week** | friday |
| **Next week** | next monday |
| **Strategic/R&D** | +7 days |
| **Not specified** | +3 days |

---

## Task Creation

Добавь строки в конец `vault/tasks.md`:

```markdown
- [ ] Отправить презентацию клиенту 📅 2026-02-03 ⏫
- [ ] Созвон с командой по проекту 📅 2026-02-04 🔼
- [ ] Написать пост про AI-агентов 📅 2026-02-07 🔽
```

### Task Title Style

User prefers: прямота, ясность, конкретика

✅ Good:
- "Отправить презентацию клиенту"
- "Созвон с командой по проекту"
- "Написать пост про [тема]"

❌ Bad:
- "Подумать о презентации"
- "Что-то с клиентом"
- "Разобраться с AI"

### Workload Balancing

If target day has 3+ tasks:
1. Find next day with < 3 tasks
2. Use that day instead
3. Mention in report: "сдвинуто на {day} (перегрузка)"

---

## Completing Tasks

Замени `[ ]` на `[x]` и добавь дату завершения:

```markdown
- [x] Отправить презентацию клиенту 📅 2026-02-03 ⏫ ✅ 2026-02-03
```

---

## Anti-Patterns (НЕ СОЗДАВАТЬ)

- ❌ "Подумать о..." → конкретизируй действие
- ❌ "Разобраться с..." → что именно сделать?
- ❌ Абстрактные задачи без Next Action
- ❌ Дубликаты существующих задач
- ❌ Задачи без дат

---

## Error Handling

If write to tasks.md fails:
1. Include EXACT error message in report
2. Continue with next entry
3. Don't mark as processed
