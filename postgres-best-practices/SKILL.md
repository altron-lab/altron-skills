---
name: postgres-best-practices
description: >-
  Postgres: схема, индексы, RLS, миграции, запросы
---

# postgres-best-practices
## Назначение

Правила Postgres от Supabase: типы данных и ограничения, индексы (составные, покрывающие, частичные), разбор планов и статистика, блокировки и транзакции, соединения и пул, RLS и права, массовые вставки и пагинация, обслуживание (vacuum/analyze), очереди и cron.
<!-- scope:begin -->
## Когда применять

- Проектируется схема БД: типы колонок, primary/foreign keys, партиционирование.
- Нужны индексы под конкретные запросы, или план запроса медленный.
- Пишется миграция с RLS-политиками и тестами на них.
- Диагностируются блокировки, дедлоки, connection exhausted, bloat.
- Нужен обзор пайплайна данных: Bronze→Silver, инварианты, тесты.
## Когда НЕ применять

- Нужна ORM-специфика или миграции конкретной ORM → `n8n-db-migrations` (для n8n), Prisma не покрыт.
- База в ClickHouse/DuckDB/SQLite — правила частично применимы, проверяй.
- Нужны только SQL-запросы без схемы и индексов → спроси напрямую.
**Связанные навыки:** см. раздел «Когда НЕ применять».
<!-- scope:end -->
## Источник и проверка

- Источник: https://github.com/supabase/agent-skills (`supabase-postgres-best-practices`)
- Лицензия: MIT
- Звёзды на момент импорта: 3201
- Дата импорта: 2026-12-07
- Статус: [проверено] содержимое прочитано вручную; скрипты из репозитория не запускались.

## Требования

Postgres (любой, в том числе Supabase). Правила разложены по `references/` — читай нужный файл: `schema-*`, `query-*`, `lock-*`, `conn-*`, `monitor-*`, `security-rls-*`, `data-*`.

## Ограничения

Каждое правило — проектное решение, а не автоматическая правка: сначала посмотри план (`EXPLAIN ANALYZE`) и реальные запросы, потом меняй. RLS требует проверки политиками на каждого пользователя.

---

# Supabase Postgres Best Practices

Comprehensive performance optimization guide for Postgres, maintained by Supabase. Contains rules across 8 categories, prioritized by impact to guide automated query optimization and schema design.

## When to Apply

Reference these guidelines when:
- Writing SQL queries or designing schemas
- Implementing indexes or query optimization
- Reviewing database performance issues
- Configuring connection pooling or scaling
- Optimizing for Postgres-specific features
- Working with Row-Level Security (RLS)

## Rule Categories by Priority

| Priority | Category | Impact | Prefix |
|----------|----------|--------|--------|
| 1 | Query Performance | CRITICAL | `query-` |
| 2 | Connection Management | CRITICAL | `conn-` |
| 3 | Security & RLS | CRITICAL | `security-` |
| 4 | Schema Design | HIGH | `schema-` |
| 5 | Concurrency & Locking | MEDIUM-HIGH | `lock-` |
| 6 | Data Access Patterns | MEDIUM | `data-` |
| 7 | Monitoring & Diagnostics | LOW-MEDIUM | `monitor-` |
| 8 | Advanced Features | LOW | `advanced-` |

## How to Use

Read individual rule files for detailed explanations and SQL examples:

```
references/query-missing-indexes.md
references/query-partial-indexes.md
references/_sections.md
```

Each rule file contains:
- Brief explanation of why it matters
- Incorrect SQL example with explanation
- Correct SQL example with explanation
- Optional EXPLAIN output or metrics
- Additional context and references
- Supabase-specific notes (when applicable)

## References

- https://www.postgresql.org/docs/current/
- https://supabase.com/docs
- https://wiki.postgresql.org/wiki/Performance_Optimization
- https://supabase.com/docs/guides/database/overview
- https://supabase.com/docs/guides/auth/row-level-security
