# first-party-tracking

> **Заглушка.** Оригинальный файл `{p}` не был включён в импорт навыка
> (источник: https://github.com/coreyhaines31/marketingskills). Ниже — то, что SKILL.md сообщает об этом файле.
> Если нужны полные таблицы и разборы — их нет локально: не выдумывай цифры и факты,
> которых нет в SKILL.md, а скажи пользователю, что справочник не приложен.

## Что говорит SKILL.md

- On the build side, this is a form field written to your CRM/analytics as a person property — see Pillar B and `references/first-party-tracking.md`.
- Use this when the user **controls the site/app** and wants to instrument attribution themselves — especially for a conversion that happens on a **domain they don't own** (a SavvyCal/Calendly/Cal.com booking, a Stripe Checkout page). This pillar is grounded in real production builds; the full runbook with code patterns is in `references/first-party-tracking.md`. The essentials:
- The pattern is tool-agnostic: identify + merge exists in PostHog, Segment, Amplitude, and via user-id in GA4; the third-party stitch works with any tool that has a metadata passthrough + webhook. PostHog + SavvyCal are the worked example in `references/first-party-tracking.md`.
