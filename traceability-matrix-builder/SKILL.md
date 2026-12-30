---
name: traceability-matrix-builder
description: >-
  Матрица трассировки требований: книга Excel
---

# traceability-matrix-builder
## Назначение

Двунаправленная трассировка в книге из 11 листов: от потребностей заинтересованных к системным и подсистемным требованиям, к компонентам, проектным элементам, тест-кейсам и результатам тестов; анализ покрытия с целевым порогом 95% по обязательным требованиям, поиск «сирот» (требований без тестов и тестов без требований), соответствие требованиям ISO 26262, ISO 21434 и IEEE 1012.
<!-- scope:begin -->
## Когда применять

- Нужно показать, что каждое требование чем-то проверяется.
- Аудит или заказчик требует матрицу трассировки.
- В требованиях и тестах потерялась связь.
- Нужно найти требования без тестов.

## Когда НЕ применять

- Нужен FMEA → `dfmea-builder`.
- Нужен план контроля → `control-plan-builder`.
- Нужны спецификации и API → `api-design`.
- Нужны требования к продукту в тексте → `feature-brief`.

**Связанные навыки:** см. раздел «Когда НЕ применять».
<!-- scope:end -->
## Источник и проверка

- Источник: https://github.com/jherrodthomas/automotive-skills-suite (`skills/traceability-matrix-builder`)
- Лицензия: MIT
- Звёзды на момент импорта: 2892
- Дата импорта: 2026-12-28
- Статус: [проверено] содержимое прочитано вручную; скрипты из репозитория не запускались.

## Требования

Python 3.x и openpyxl; пересчёт формул требует LibreOffice (`soffice`).

## Ограничения

Порог покрытия 95% — методологический ориентир, а не юридическое требование: решение по фактическому порогу принимает пользователь. Скрипты при импорте не запускались.

---

## Overview

Generates a multi-tab ISO 26262 compliant Traceability Matrix (11-tab xlsx) documenting bidirectional traceability from needs through tests with gap identification.

## Inputs

JSON with stakeholder needs, requirements (system/subsystem/component levels), design elements, and test cases with cross-references.

## Outputs

11-tab workbook:
1. **Title** — Project, scope
2. **Document Control** — Version history
3. **Trace Source Catalog** — All source elements (needs, reqs, design, tests)
4. **Forward Traceability** — Needs to tests forward trace
5. **Backward Traceability** — Tests to needs backward trace
6. **Coverage Analysis** — Orphan requirements and orphan tests
7. **Trace Quality Metrics** — Coverage %, completeness stats
8. **Gap Identification** — Missing links, untraceable items
9. **Trace Convention Rules** — ID patterns, link rules
10. **Validation Rules** — Coverage requirements (95% mandatory)
11. **References** — Standards, scope documents

## Usage

```bash
python scripts/generate_trace.py input.json output.xlsx
```
