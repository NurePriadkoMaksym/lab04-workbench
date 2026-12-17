---
type: a11y-audit-report
standard: WCAG 2.2
screen: "Task Details Page"
conformance: fails_A
status: approved
violations: 5
critical: 0
serious: 3
generated: 2026-12-17T13:05:49
run_id: 11
model: "gemini-3.1-flash-lite"
kb_refs:
  - "[[Клієнтська частина React#Сторінки і маршрути]]"
  - "[[Доменна модель Tasky#Сутності]]"
---
# Звіт аудиту доступності (WCAG 2.2): Task Details Page

- **Відповідність:** `fails_A`
- **Статус аудиту:** схвалено рецензентом (report_critic); чернеток: 1
- **Порушень:** 5 (critical 0, serious 3, moderate 2, minor 0)

## Висновок

The Task Details page currently presents several accessibility barriers, primarily regarding form labeling, color contrast, and assistive technology notifications. Users relying on screen readers face difficulties navigating inputs and status updates due to missing labels and unannounced dynamic content. Improving the semantic structure and contrast ratios will significantly enhance usability for all users.

## Порушення

| # | Критерій | Рівень | Серйозність | Елемент | Проблема | Виправлення |
|---|---|---|---|---|---|---|
| 1 | 1.3.1 Info and Relationships | A | serious | Textarea for comment | The comment input lacks an explicit label, making its purpose unclear to assistive technology. | Add a visible <label> or use aria-label='Add a comment' to identify the textarea's purpose. |
| 2 | 4.1.3 Status Messages | AA | serious | StatusMessage component | Dynamic error messages are not explicitly announced to screen readers as live regions. | Apply role='status' or role='alert' to the StatusMessage container for proper announcement. |
| 3 | 1.4.3 Contrast (Minimum) | AA | serious | Priority/Status labels, comment timestamps | Low contrast ratios (e.g., slate-500 text) may be illegible for users with visual impairments. | Increase text color contrast to meet the 4.5:1 ratio requirement. |
| 4 | 1.1.1 Non-text Content | A | moderate | Buttons (Edit/Delete) and InfoBlock icons | Functional icons lack descriptive accessible names, making buttons ambiguous for screen readers. | Add aria-label attributes to buttons or use aria-hidden='true' on decorative icons. |
| 5 | 1.4.1 Use of Color | A | moderate | Priority and Status labels | Color is the only indicator for priority/status categories, preventing perception for colorblind users. | Add icons or text prefixes to ensure status/priority is discernable without color reliance. |

## Завдання для розробника

- [ ] **1.3.1 Info and Relationships** (A, serious) — `Textarea for comment`: Add a visible <label> or use aria-label='Add a comment' to identify the textarea's purpose.
- [ ] **4.1.3 Status Messages** (AA, serious) — `StatusMessage component`: Apply role='status' or role='alert' to the StatusMessage container for proper announcement.
- [ ] **1.4.3 Contrast (Minimum)** (AA, serious) — `Priority/Status labels, comment timestamps`: Increase text color contrast to meet the 4.5:1 ratio requirement.
- [ ] **1.1.1 Non-text Content** (A, moderate) — `Buttons (Edit/Delete) and InfoBlock icons`: Add aria-label attributes to buttons or use aria-hidden='true' on decorative icons.
- [ ] **1.4.1 Use of Color** (A, moderate) — `Priority and Status labels`: Add icons or text prefixes to ensure status/priority is discernable without color reliance.

## Першочергові виправлення

1. Add explicit labels to the comment textarea to satisfy 1.3.1, 2.1.1 and 4.1.2.
2. Ensure StatusMessage uses ARIA live regions to comply with 4.1.3.
3. Update text color shades to meet minimum 4.5:1 contrast standards per 1.4.3.
4. Add aria-label attributes to action buttons to clarify their function per 1.1.1.
5. Supplement color-coded status badges with descriptive text to satisfy 1.4.1.

## Контекст проєкту (база знань)

- [[Клієнтська частина React#Сторінки і маршрути]]
- [[Доменна модель Tasky#Сутності]]

---
*Звіт підготовлено мультиагентною системою (3 аудитори, укладач, рецензент) і перевірено детермінованими правилами WCAG 2.2. Остаточне рішення — за UX-дизайнером.*
