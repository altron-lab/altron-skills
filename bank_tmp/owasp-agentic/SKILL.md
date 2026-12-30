---
name: owasp-agentic
description: >-
  OWASP Top 10 для агентных приложений: риски
---

# owasp-agentic
## Назначение

OWASP Top 10 for Agentic Applications (2026) как машиночитаемая база: ASI01 подмена цели агента, ASI02 злоупотребление инструментами, ASI03 злоупотребление личностью и правами, ASI04 supply chain, ASI05 неожиданное выполнение кода, ASI06 отравление памяти и контекста, ASI07 небезопасная коммуникация между агентами, ASI08 каскадные отказы, ASI09 эксплуатация доверия «человек — агент», ASI10 rogue-агенты.
<!-- scope:begin -->
## Когда применять

- Проверяется безопасность агентной системы: цель, инструменты, память, обмен сообщениями между агентами.
- Нужно понять, чем атакуют agentic-систему, и придумать защиту.
- Нужно зафиксировать риски агента в реестре.
## Когда НЕ применять

- Классическая безопасность веб-приложения (OWASP Top 10 веб) → `web-perimeter-owasp-audit`.
- Ревью кода на уязвимости → `security-review`.
- LLM-специфичные риски без агентного контура → `owasp-llm`.
**Связанные навыки:** см. раздел «Когда НЕ применять».
<!-- scope:end -->
## Источник и проверка

- Источник: https://github.com/microsoft/hve-core (`security/owasp-agentic`)
- Лицензия: CC-BY-SA-4.0 (по frontmatter скилла)
- Звёзды на момент импорта: 1663
- Дата импорта: 2026-12-07
- Статус: [проверено] содержимое прочитано вручную; скрипты из репозитория не запускались.

## Требования

Только чтение: каталог `references/` — по одному файлу на риск плюс индекс `00-vulnerability-index.md`.

## Ограничения

База знаний, а не сканер: она не скажет, уязвима ли конкретная система — нужно сопоставить её поведение с каждым ASI-кодом. Атрибуция обязательна (CC BY-SA-4.0): OWASP Agentic Security Initiative.

---

# OWASP® Agentic Top 10 — Skill Entry

This `SKILL.md` is the **entrypoint** for the OWASP Agentic Top 10 skill.

The skill encodes the **OWASP Top 10 for Agentic Applications (2026)** as structured,
machine-readable references that an agent can query to identify, assess, and remediate
security risks in AI agent systems.

## Normative references (Agentic Top 10)

1. [00 Vulnerability Index](references/00-vulnerability-index.md)
2. [01 Agent Goal Hijack](references/01-agent-goal-hijack.md)
3. [02 Tool Misuse and Exploitation](references/02-tool-misuse-and-exploitation.md)
4. [03 Identity and Privilege Abuse](references/03-identity-and-privilege-abuse.md)
5. [04 Agentic Supply Chain Vulnerabilities](references/04-agentic-supply-chain-vulnerabilities.md)
6. [05 Unexpected Code Execution](references/05-unexpected-code-execution.md)
7. [06 Memory and Context Poisoning](references/06-memory-and-context-poisoning.md)
8. [07 Insecure Inter-Agent Communication](references/07-insecure-inter-agent-communication.md)
9. [08 Cascading Failures](references/08-cascading-failures.md)
10. [09 Human-Agent Trust Exploitation](references/09-human-agent-trust-exploitation.md)
11. [10 Rogue Agents](references/10-rogue-agents.md)

## Skill layout

* `SKILL.md` — this file (skill entrypoint).
* `references/` — the Agentic Top 10 normative documents.
  * `00-vulnerability-index.md` — index of all vulnerability identifiers, categories, and cross-references.
  * `01` through `10` — one document per vulnerability aligned with OWASP Agentic Security numbering.

## Third-Party Attribution

Copyright © OWASP Foundation.
OWASP® Top 10 for Agentic Applications (2026) content is derived from works by the
OWASP Foundation, licensed under CC BY-SA 4.0
(<https://creativecommons.org/licenses/by-sa/4.0/>).
Source: <https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/>
Modifications: Vulnerability descriptions restructured into agent-consumable reference
documents with added detection and remediation guidance.
OWASP® is a registered trademark of the OWASP Foundation. Use does not imply endorsement.
