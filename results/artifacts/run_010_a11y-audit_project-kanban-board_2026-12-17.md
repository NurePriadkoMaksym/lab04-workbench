---
type: a11y-audit-report
standard: WCAG 2.2
screen: "Project Kanban Board"
conformance: fails_A
status: approved
violations: 9
critical: 1
serious: 5
generated: 2026-12-17T13:05:27
run_id: 10
model: "gemini-3.1-flash-lite"
kb_refs:
  - "[[Канбан-дошка і статуси завдань#Пошук і фільтри]]"
  - "[[Канбан-дошка і статуси завдань#Початковий проєкт]]"
---
# Звіт аудиту доступності (WCAG 2.2): Project Kanban Board

- **Відповідність:** `fails_A`
- **Статус аудиту:** схвалено рецензентом (report_critic); чернеток: 1
- **Порушень:** 9 (critical 1, serious 5, moderate 2, minor 1)

## Висновок

Сторінка дошки проєкту має критичні проблеми з доступністю, особливо в частині навігації та керування завданнями. Використання нативного HTML5 drag-and-drop унеможливлює роботу з дошкою для користувачів клавіатури, а відсутність програмних міток для інтерактивних елементів перешкоджає повноцінній взаємодії через скрінрідери. Потрібна термінова модернізація механізмів переміщення завдань та додавання текстових альтернатив для всіх іконок.

## Порушення

| # | Критерій | Рівень | Серйозність | Елемент | Проблема | Виправлення |
|---|---|---|---|---|---|---|
| 1 | 2.1.1 Keyboard | A | critical | Task cards with draggable attribute | Task cards are implemented using native HTML5 drag-and-drop, which is not keyboard-accessible by default. | Implement keyboard-based task reordering using ARIA live regions and dedicated move buttons or a keyboard-friendly drag-and-drop library. |
| 2 | 1.1.1 Non-text Content | A | serious | button (Search), icon (Plus), icon (GripVertical), icon (UsersRound) | The button and icons lack accessible names or aria-labels for screen reader users. | Add aria-label attributes to the search button and decorative icons, or ensure proper labeling for actionable controls. |
| 3 | 1.3.1 Info and Relationships | A | serious | input (Search tasks) | The search input field lacks a visible label linked via 'for' or 'aria-labelledby'. | Use a <label> element or aria-label to programmatically associate the input with its purpose. |
| 4 | 2.5.7 Dragging Movements | AA | serious | Kanban columns / Tasks | The interface relies exclusively on drag-and-drop functionality for reordering tasks between columns without a single-pointer alternative. | Add an alternative method to move tasks using single-pointer clicks (e.g., an 'Actions' menu on each task with 'Move to' options). |
| 5 | 4.1.2 Name, Role, Value | A | serious | Search button in form | The button with the search icon lacks an accessible name, making its function unknown to screen reader users. | Add 'aria-label="Search"' or a visually hidden text label inside the button. |
| 6 | 4.1.2 Name, Role, Value | A | serious | Input field for searching | The input lacks a programmatic label or an accessible name despite having a placeholder. | Add an associated <label> or 'aria-label="Search tasks"' attribute to the input. |
| 7 | 1.4.3 Contrast (Minimum) | AA | moderate | p (text-slate-500), span (text-slate-500) | Light slate gray text on white background may not meet the 4.5:1 contrast ratio required for small text. | Darken the slate-500 text color to ensure sufficient contrast. |
| 8 | 4.1.2 Name, Role, Value | A | moderate | Task drag handle (GripVertical) | The drag handle icon is decorative and does not convey its role or purpose to assistive technology. | Add 'aria-label="Drag task"' to the element or the surrounding container. |
| 9 | 2.4.1 Bypass Blocks | A | minor | Page structure | The page lacks a mechanism to bypass repeated navigation headers and jump directly to the main Kanban content. | Add a 'Skip to main content' link as the first focusable element on the page. |

## Завдання для розробника

- [ ] **2.1.1 Keyboard** (A, critical) — `Task cards with draggable attribute`: Implement keyboard-based task reordering using ARIA live regions and dedicated move buttons or a keyboard-friendly drag-and-drop library.
- [ ] **1.1.1 Non-text Content** (A, serious) — `button (Search), icon (Plus), icon (GripVertical), icon (UsersRound)`: Add aria-label attributes to the search button and decorative icons, or ensure proper labeling for actionable controls.
- [ ] **1.3.1 Info and Relationships** (A, serious) — `input (Search tasks)`: Use a <label> element or aria-label to programmatically associate the input with its purpose.
- [ ] **2.5.7 Dragging Movements** (AA, serious) — `Kanban columns / Tasks`: Add an alternative method to move tasks using single-pointer clicks (e.g., an 'Actions' menu on each task with 'Move to' options).
- [ ] **4.1.2 Name, Role, Value** (A, serious) — `Search button in form`: Add 'aria-label="Search"' or a visually hidden text label inside the button.
- [ ] **4.1.2 Name, Role, Value** (A, serious) — `Input field for searching`: Add an associated <label> or 'aria-label="Search tasks"' attribute to the input.
- [ ] **1.4.3 Contrast (Minimum)** (AA, moderate) — `p (text-slate-500), span (text-slate-500)`: Darken the slate-500 text color to ensure sufficient contrast.
- [ ] **4.1.2 Name, Role, Value** (A, moderate) — `Task drag handle (GripVertical)`: Add 'aria-label="Drag task"' to the element or the surrounding container.
- [ ] **2.4.1 Bypass Blocks** (A, minor) — `Page structure`: Add a 'Skip to main content' link as the first focusable element on the page.

## Першочергові виправлення

1. Впровадити клавіатурну навігацію для переміщення завдань між колонками.
2. Додати aria-label для кнопки пошуку та поля вводу пошуку.
3. Забезпечити альтернативний метод переміщення завдань (наприклад, через меню дій).
4. Додати aria-label до всіх декоративних іконок, що мають функціональне значення.
5. Збільшити контрастність тексту з класом text-slate-500 до стандарту 4.5:1.

## Контекст проєкту (база знань)

- [[Канбан-дошка і статуси завдань#Пошук і фільтри]]
- [[Канбан-дошка і статуси завдань#Початковий проєкт]]

---
*Звіт підготовлено мультиагентною системою (3 аудитори, укладач, рецензент) і перевірено детермінованими правилами WCAG 2.2. Остаточне рішення — за UX-дизайнером.*
