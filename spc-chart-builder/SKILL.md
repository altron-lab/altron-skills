---
name: spc-chart-builder
description: >-
  SPC: контрольные карты и индексы качества
---

# spc-chart-builder
## Назначение

Статистическое управление процессом: книга из 11 листов с картами Xbar-R или Xbar-S, формульными средними, размахом и стандартным отклонением по подгруппам, контрольными пределами по константам AIAG (A2, D3, D4), индексамиCp, Cpk, Pp, Ppk, распознаванием выхода из контроля по правилам Western Electric и Nelson (включая 8 точек подряд) и выводом о стабильности и годности процесса.
<!-- scope:begin -->
## Когда применять

- Нужно следить за разбросом размера или веса детали.
- Нужно посчитать Cpk по измерениям.
- Процесс «поплыл» — нужен контроль по картам.
- Нужно оценить, способен ли процесс укладываться в допуск.

## Когда НЕ применять

- Нужен план контроля производства → `control-plan-builder`.
- Нужен DFMEA → `dfmea-builder`.
- Нужны финансовые метрики и риски → `risk-metrics`, `cash-flow-snapshot`.
- Данных пока нет — сначала собрать измерения.

**Связанные навыки:** см. раздел «Когда НЕ применять».
<!-- scope:end -->
## Источник и проверка

- Источник: https://github.com/jherrodthomas/automotive-skills-suite (`skills/spc-chart-builder`)
- Лицензия: MIT
- Звёзды на момент импорта: 2892
- Дата импорта: 2026-12-28
- Статус: [проверено] содержимое прочитано вручную; скрипты из репозитория не запускались.

## Требования

Python 3.x и openpyxl; пересчёт формул требует LibreOffice (`soffice`).

## Ограничения

Нужен хотя бы минимальный объём данных по подгруппам: на 10–20 замерах индексы Cp/Cpk статистически неустойчивы, и книга это не предупредит. Скрипты при импорте не запускались.

---

# SPC Chart Builder

Statistical Process Control monitors process variation over time via control charts (typically Xbar-R for individuals). This skill produces a complete, audit-ready SPC workbook with formula-driven Xbar, Range (R), Stdev (S), control limits, Cpk/Ppk capability indices, and automatic detection of out-of-control patterns per AIAG rules.

## When to use this skill

Use whenever the user wants to:
- Monitor process variation with control charts
- Calculate process capability (Cpk, Ppk)
- Detect special causes (out-of-control signals)
- Assess process stability over time
- Document SPC study for audit
- Set control limits based on sample data

## Workflow

1. **Process definition** — characteristic, measurement method, sampling frequency
2. **Subgroup data collection** — raw measurements organized by subgroup
3. **Subgroup statistics** — Xbar, Range (R) or Stdev (S) per subgroup; formula-driven
4. **Control limits** — UCL/CL/LCL from Xbar-bar and R-bar using AIAG constants (A2, D3, D4)
5. **Process capability** — Cp, Cpk, Pp, Ppk from USL/LSL and process sigma
6. **Out-of-control rules** — Western Electric / Nelson rules: 1 point >3σ, 2 of 3 >2σ, 4 of 5 >1σ, 8 in row
7. **Process stability** — assess and investigate special causes
8. **Recommendations** — process is stable & capable / stable but not capable / not stable

Formulas auto-recalc on data changes. Always use this skill instead of producing freeform control chart in chat.
---
