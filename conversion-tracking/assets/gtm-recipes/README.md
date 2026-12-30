# README

> **Заглушка.** Оригинальный файл `{p}` не был включён в импорт навыка
> (источник: https://github.com/coreyhaines31/marketingskills). Ниже — то, что SKILL.md сообщает об этом файле.
> Если нужны полные таблицы и разборы — их нет локально: не выдумывай цифры и факты,
> которых нет в SKILL.md, а скажи пользователю, что справочник не приложен.

## Что говорит SKILL.md

- **Consent comes before the first tag.** The recipes' ad tags need `ad_storage` consent (GA4 `analytics_storage`), so where a banner defaults to denied they wait for consent. If the site serves the EEA, UK, or other consent-regulated regions, confirm its consent setup before importing, and never strip the requirements to force a tag. Details in `assets/gtm-recipes/README.md`.
- Assets: [`assets/snippets/README.md`](assets/snippets/README.md) holds paste-in success detectors for 22 lead-gen tools, plus four universal patterns for the moments no form tool owns: phone call clicks (the most under-tracked conversion in local services), file downloads, thank-you page arrivals, and a generic AJAX success pattern. [`assets/gtm-recipes/README.md`](assets/gtm-recipes/README.md) holds the importable GTM containers (detection and send, with event names in [`event-map.json`](assets/gtm-recipes/event-map.json)), and `scripts/build_recipe.py` merges them with the user's IDs into one import file.
