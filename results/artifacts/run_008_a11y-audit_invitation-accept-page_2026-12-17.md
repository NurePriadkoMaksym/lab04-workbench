---
type: a11y-audit-report
standard: WCAG 2.2
screen: "Invitation Accept Page"
conformance: fails_A
status: approved
violations: 4
critical: 0
serious: 2
generated: 2026-12-17T13:04:40
run_id: 8
model: "gemini-3.1-flash-lite"
kb_refs:
  - "[[Клієнтська частина React#Принципи UI]]"
  - "[[Клієнтська частина React#Сторінки і маршрути]]"
  - "[[Запрошення до команди#Прийняття]]"
---
# Звіт аудиту доступності (WCAG 2.2): Invitation Accept Page

- **Відповідність:** `fails_A`
- **Статус аудиту:** схвалено рецензентом (report_critic); чернеток: 1
- **Порушень:** 4 (critical 0, serious 2, moderate 1, minor 1)

## Висновок

Сторінка прийняття запрошення має проблеми з доступністю динамічного контенту та іконок. Відсутність сповіщень про зміни статусу через aria-live заважає користувачам допоміжних технологій зрозуміти результат операції. Також існують технічні недоліки в маркуванні декоративних елементів, які потребують виправлення для покращення інклюзивності інтерфейсу.

## Порушення

| # | Критерій | Рівень | Серйозність | Елемент | Проблема | Виправлення |
|---|---|---|---|---|---|---|
| 1 | 1.3.1 Info and Relationships | A | serious | StatusMessage component container | Статус повідомлення оновлюється динамічно, але не має належної ролі (status або alert), тому не оголошується допоміжними технологіями. | Додати атрибут role='status' або role='alert' до контейнера компонента StatusMessage. |
| 2 | 4.1.3 Status Messages | AA | serious | StatusMessage component rendering dynamic state | Динамічні повідомлення про успіх або помилку прийняття запрошення не оголошуються автоматично для користувачів з екранними читцями. | Додати 'role="status"' або 'aria-live="polite"' до контейнера StatusMessage для автоматичного сповіщення користувача. |
| 3 | 2.4.3 Focus Order | A | moderate | Dynamic status messages in StatusMessage component | При зміні статусу фокус клавіатури не корелюється з оновленням, що ускладнює навігацію користувачам з порушеннями зору. | Використати aria-live='polite' для контейнера, щоб забезпечити коректне сповіщення про зміну стану без примусового переміщення фокусу. |
| 4 | 1.1.1 Non-text Content | A | minor | div containing CheckCircle2 or MailCheck icon | Декоративні іконки не мають aria-hidden='true', через що екранні читці можуть помилково сприймати їх як зображення. | Додати атрибут aria-hidden='true' до обгортки іконки або безпосередньо до компонентів Lucide. |

## Завдання для розробника

- [ ] **1.3.1 Info and Relationships** (A, serious) — `StatusMessage component container`: Додати атрибут role='status' або role='alert' до контейнера компонента StatusMessage.
- [ ] **4.1.3 Status Messages** (AA, serious) — `StatusMessage component rendering dynamic state`: Додати 'role="status"' або 'aria-live="polite"' до контейнера StatusMessage для автоматичного сповіщення користувача.
- [ ] **2.4.3 Focus Order** (A, moderate) — `Dynamic status messages in StatusMessage component`: Використати aria-live='polite' для контейнера, щоб забезпечити коректне сповіщення про зміну стану без примусового переміщення фокусу.
- [ ] **1.1.1 Non-text Content** (A, minor) — `div containing CheckCircle2 or MailCheck icon`: Додати атрибут aria-hidden='true' до обгортки іконки або безпосередньо до компонентів Lucide.

## Першочергові виправлення

1. Додати role='status' до контейнера StatusMessage.
2. Встановити aria-hidden='true' на всі декоративні іконки.
3. Налаштувати aria-live='polite' для динамічних повідомлень.

## Контекст проєкту (база знань)

- [[Клієнтська частина React#Принципи UI]]
- [[Клієнтська частина React#Сторінки і маршрути]]
- [[Запрошення до команди#Прийняття]]

---
*Звіт підготовлено мультиагентною системою (3 аудитори, укладач, рецензент) і перевірено детермінованими правилами WCAG 2.2. Остаточне рішення — за UX-дизайнером.*
