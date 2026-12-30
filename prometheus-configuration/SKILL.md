---
name: prometheus-configuration
description: >-
  Prometheus: сбор метрик, правила, алерты
---

# prometheus-configuration
## Назначение

Настройка Prometheus: scrape-конфигурация, метрики и их кардинальность, recording rules, правила алертов, service discovery, ретенция, relabeling, федерация и внешнее хранилище. Подробные паттерны — в `references/details.md`.
<!-- scope:begin -->
## Когда применять

- Разворачивается или настраивается мониторинг на Prometheus.
- Нужно описать метрики сервиса и правила алертов.
- Нужно понять, как чистить и ретенцию метрик.
## Когда НЕ применять

- Нужны дашборды → `grafana-dashboards`.
- Нужен трассинг запросов → `distributed-tracing`.
- Нужно спланировать SLO → `performance-slo-planner`.
**Связанные навыки:** см. раздел «Когда НЕ применять».
<!-- scope:end -->
## Источник и проверка

- Источник: https://github.com/wshobson/agents (`observability-monitoring/prometheus-configuration`)
- Лицензия: MIT
- Звёзды на момент импорта: 43562
- Дата импорта: 2026-12-14
- Статус: [проверено] содержимое прочитано вручную; скрипты из репозитория не запускались.

## Требования

Prometheus 2.x; примеры конфигурации и PromQL — в `references/details.md`.

## Ограничения

Базовые правила и практики, не готовый конфиг под твой стек. Имена метрик и пороги алертов задаёт твоя система, а не скилл.

---

# Prometheus Configuration

Complete guide to Prometheus setup, metric collection, scrape configuration, and recording rules.

## Purpose

Configure Prometheus for comprehensive metric collection, alerting, and monitoring of infrastructure and applications.

## When to Use

- Set up Prometheus monitoring
- Configure metric scraping
- Create recording rules
- Design alert rules
- Implement service discovery

## Detailed patterns and worked examples

Detailed pattern documentation lives in `references/details.md`. Read that file when the navigation tier above is insufficient.

## Best Practices

1. **Use consistent naming** for metrics (prefix_name_unit)
2. **Set appropriate scrape intervals** (15-60s typical)
3. **Use recording rules** for expensive queries
4. **Implement high availability** (multiple Prometheus instances)
5. **Configure retention** based on storage capacity
6. **Use relabeling** for metric cleanup
7. **Monitor Prometheus itself**
8. **Implement federation** for large deployments
9. **Use Thanos/Cortex** for long-term storage
10. **Document custom metrics**

## Troubleshooting

**Check scrape targets:**

```bash
curl http://localhost:9090/api/v1/targets
```

**Check configuration:**

```bash
curl http://localhost:9090/api/v1/status/config
```

**Test query:**

```bash
curl 'http://localhost:9090/api/v1/query?query=up'
```


## Related Skills

- `grafana-dashboards` - For visualization
- `slo-implementation` - For SLO monitoring
- `distributed-tracing` - For request tracing
