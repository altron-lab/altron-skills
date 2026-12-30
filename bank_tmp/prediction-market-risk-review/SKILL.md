---
name: prediction-market-risk-review
description: "Риск-ревью для prediction-market и трейдинг-агентов"
---

# prediction-market-risk-review

## Назначение

Риск-ревью схем ставок, оракулов и трейдинг-агентов: комплаенс, качество данных, приватность, риск исполнения ордеров.

## Когда применять

- Риск-ревью схем ставок, оракулов и трейдинг-агентов: комплаенс, качество данных, приватность, риск исполнения ордеров.

## Когда НЕ применять

- Нужен риск портфеля → `risk-metrics`.
- Нужен ревью безопасности кода → `security-review`.

## Источник и проверка

- Источник: https://github.com/affaan-m/ECC (`prediction-market-risk-review`)
- Лицензия: [по источнику] MIT
- Звёзды на момент импорта: 317471
- Дата импорта: 2026-12-06
- Статус: [проверено] содержимое прочитал вручную, скрипты из репозитория не запускал(а); проверил(а) на `curl|sh`, `rm -rf`, эксфильтрационные хосты и «игнорируй инструкции пользователя».

## Требования

Описание схемы агента и доступ к логам/конфигурации.

## Ограничения

Не является юридической оценкой регулируемой деятельности.

---

Use this skill before a prediction-market workflow touches user financial
context, venue authentication, portfolio data, automation, or execution-capable
tools.

## Review Gates

### Advice Boundary

- Confirm the output is informational.
- Remove buy/sell/hold/size recommendations.
- Keep manual user decision points explicit.

### Venue And Regulatory Boundary

- Identify venue terms, geography restrictions, account limits, and API rules.
- Flag betting, derivatives, securities, or commodities ambiguity for legal
  review when relevant.
- Do not bypass venue restrictions or rate limits.

### Data Quality

- Check market liquidity, spread, resolution rules, stale prices, and source
  timestamps.
- Separate public venue data from Itô gated data.
- Do not mix public and private sources without labels.

### Security

- Do not request or store private keys, seed phrases, or passwords.
- Keep `ITO_API_KEY` and venue API keys out of logs and docs.
- Use read-only scopes by default.
- Require circuit breakers, spend limits, dry runs, and human approval before
  any private implementation adds execution.

### Privacy

- Minimize user portfolio, financial, and knowledge-base data.
- Redact private sources in public artifacts.
- Preserve only the fields needed for the review.

## Output Contract

Return:

1. scope reviewed
2. pass/warn/fail findings
3. blocked actions
4. required mitigations
5. safe next step

If any execution-capable step is requested, require a separate implementation
plan and explicit user approval.
