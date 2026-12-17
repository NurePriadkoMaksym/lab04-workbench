---
type: a11y-audit-report
standard: WCAG 2.2
screen: "AuthPage: Вхід та Реєстрація"
conformance: fails_A
status: approved
violations: 6
critical: 0
serious: 2
generated: 2026-12-17T13:01:28
run_id: 1
model: "gemini-3.1-flash-lite"
kb_refs:
  - "[[Клієнтська частина React#Сторінки і маршрути]]"
  - "[[Клієнтська частина React#Принципи UI]]"
---
# Звіт аудиту доступності (WCAG 2.2): AuthPage: Вхід та Реєстрація

- **Відповідність:** `fails_A`
- **Статус аудиту:** схвалено рецензентом (report_critic); чернеток: 1
- **Порушень:** 6 (critical 0, serious 2, moderate 3, minor 1)

## Висновок

Сторінка автентифікації має суттєві недоліки доступності, зокрема відсутність явних програмних зв'язків між мітками полів та самими полями введення. Також необхідно покращити сповіщення про помилки для екранних дикторів та забезпечити належний контраст текстових елементів. Виправлення цих критичних та помірних зауважень забезпечить кращу сумісність із допоміжними технологіями.

## Порушення

| # | Критерій | Рівень | Серйозність | Елемент | Проблема | Виправлення |
|---|---|---|---|---|---|---|
| 1 | 2.1.1 Keyboard | A | serious | Form input elements | Fields like email or password are not explicitly associated with their <label> elements using the 'for'/'id' relationship. | Add an 'id' attribute to each input and a matching 'htmlFor' attribute to each label element. |
| 2 | 4.1.3 Status Messages | AA | serious | StatusMessage component | The application handles errors, but it is not clear if the StatusMessage component uses role='alert' or aria-live regions to inform screen reader users of authentication failures. | Ensure the StatusMessage component renders content within an element marked with 'role="alert"' or 'aria-live="assertive"'. |
| 3 | 1.3.1 Info and Relationships | A | moderate | Input fields labels | Input labels are implemented using span elements inside labels, which is generally fine, but ensure the association is explicit. | Explicitly link inputs to labels using 'htmlFor' and 'id' attributes instead of wrapping them if necessary for specific screen reader behavior. |
| 4 | 1.4.3 Contrast (Minimum) | AA | moderate | Paragraphs with text-slate-500 class | The grey text color used for descriptions and footers may not meet the 4.5:1 contrast ratio against the white background. | Use a darker shade of grey or increase the font weight to ensure minimum contrast requirements are met. |
| 5 | 3.3.2 Labels or Instructions | A | moderate | input[name='password'] | The password input does not provide explicit instructions about requirements (e.g., minimum length of 8 characters during registration) before the user interacts with the field. | Add a text description or helper text near the password field explaining the minimum length requirements for new accounts. |
| 6 | 1.1.1 Non-text Content | A | minor | LockKeyhole icon | The decorative lock icon inside the form header lacks a text alternative or 'aria-hidden' attribute. | Add aria-hidden='true' to the LockKeyhole icon component. |

## Завдання для розробника

- [ ] **2.1.1 Keyboard** (A, serious) — `Form input elements`: Add an 'id' attribute to each input and a matching 'htmlFor' attribute to each label element.
- [ ] **4.1.3 Status Messages** (AA, serious) — `StatusMessage component`: Ensure the StatusMessage component renders content within an element marked with 'role="alert"' or 'aria-live="assertive"'.
- [ ] **1.3.1 Info and Relationships** (A, moderate) — `Input fields labels`: Explicitly link inputs to labels using 'htmlFor' and 'id' attributes instead of wrapping them if necessary for specific screen reader behavior.
- [ ] **1.4.3 Contrast (Minimum)** (AA, moderate) — `Paragraphs with text-slate-500 class`: Use a darker shade of grey or increase the font weight to ensure minimum contrast requirements are met.
- [ ] **3.3.2 Labels or Instructions** (A, moderate) — `input[name='password']`: Add a text description or helper text near the password field explaining the minimum length requirements for new accounts.
- [ ] **1.1.1 Non-text Content** (A, minor) — `LockKeyhole icon`: Add aria-hidden='true' to the LockKeyhole icon component.

## Першочергові виправлення

1. Додати id для всіх полів вводу та відповідні htmlFor у label для коректної асоціації.
2. Налаштувати StatusMessage з використанням role='alert' для озвучення помилок автентифікації.
3. Додати текстову підказку про вимоги до довжини пароля біля відповідного поля.
4. Застосувати aria-hidden='true' до декоративної іконки LockKeyhole.
5. Збільшити контрастність тексту з класом text-slate-500 до стандартів WCAG.

## Контекст проєкту (база знань)

- [[Клієнтська частина React#Сторінки і маршрути]]
- [[Клієнтська частина React#Принципи UI]]

---
*Звіт підготовлено мультиагентною системою (3 аудитори, укладач, рецензент) і перевірено детермінованими правилами WCAG 2.2. Остаточне рішення — за UX-дизайнером.*
