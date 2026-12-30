# ecommerce-platforms

> **Заглушка.** Оригинальный файл `{p}` не был включён в импорт навыка
> (источник: https://github.com/coreyhaines31/marketingskills). Ниже — то, что SKILL.md сообщает об этом файле.
> Если нужны полные таблицы и разборы — их нет локально: не выдумывай цифры и факты,
> которых нет в SKILL.md, а скажи пользователю, что справочник не приложен.

## Что говорит SKILL.md

- For ecommerce, the order record is the source of truth, so use the platform's own confirmed-order surface rather than rebuilding the inference. On Shopify that means web pixels or a native channel. On WooCommerce it means the server-side order hooks. Platform specifics, including which older methods no longer work, are in `references/ecommerce-platforms.md`.
- **The platform calendar.** Tracking that "just stopped" increasingly has a dated, platform-wide cause, so check the calendar before starting a deep dive. The current ones worth knowing about are these. Shopify removed Additional Scripts from the Thank you and Order status pages for all remaining stores on **26 August 2026** (Plus stores went through it on 28 August 2025, and storefront script tags follow on 1 March 2027). And WooCommerce's Blocks checkout doesn't fire the classic hooks that many tracking plugins depend on, so tracking often dies in a checkout redesign. Details and fixes for both are in `references/ecommerce-platforms.md`.
- | Shopify, WooCommerce, and other store platforms, including the deprecation dates | `references/ecommerce-platforms.md` |
