---
tags: [demo, frontend, ui]
source: "Демонстраційна нотатка (не справжня база знань)"
updated: 2026-12-17
---
# Принципи UI Tasky

## Доступність
Інтерфейс Tasky має відповідати WCAG 2.2 рівня AA. Кнопки з іконками отримують aria-label, поля форм мають видимі підписи label, контраст тексту не менше 4.5:1.

## Компоненти
Стилі задаються класами Tailwind CSS (btn-primary, btn-secondary, input, panel), іконки — lucide-react. Повідомлення про помилки показує компонент StatusMessage.
