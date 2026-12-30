---
name: secscan-toolkit
description: >-
  Практика бесплатной проверки защиты своих систем на Windows: RustScan (скан открытых портов, официальный Windows-релиз, без ключей), Nuclei (шаблоны известных уязвимостей, MIT, официальный Windows-релиз, без ключей), Lynis (аудит ОС — только Linux/macOS, на Windows не работает). Использовать, когда нужно проверить свои локальные порты или свои облачные приложения на открытые эндпоинты, экспозиции и TLS, не трогая чужие хосты. Методология аудита веб-периметра — в навыке web-perimeter-owasp-audit, адверсарный разбор кода — в bug-hunter.
---

# secscan-toolkit

## Назначение

Рабочая рукопись по бесплатным инструментам проверки защиты, которые уже стоят на ноутбуке в `C:\Tools\secscan`:

- **RustScan** — быстрый скан открытых TCP-портов. Windows-сборка официальная, без ключей и регистраций.
- **Nuclei** — шаблоны известных уязвимостей и экспозиций (projectdiscovery). MIT, Windows-сборка официальная, без ключей.
- **Lynis** — аудит и hardening ОС. **На Windows не поддерживается** (только Linux/macOS/UNIX); на Windows использовать как справочный чек-лист, а не как запускаемый инструмент.

Этот навык — про **инструменты и их безопасный запуск**. Методику разбора веб-периметра (`web-perimeter-owasp-audit`) и адверсарный анализ кода (`bug-hunter`) не дублируем.

## Когда применять

- Нужно понять, какие локальные порты слушает наш стек (например, порты Альтрона 18789/18790/18791) — RustScan.
- Нужно проверить свои облачные приложения на типовые экспозиции: `/openapi.json`, `/robots.txt`, забытые debug-эндпоинты, отсутствие security-заголовков — Nuclei (только шаблоны `info`/`http`/`ssl`).
- Нужно проверить TLS собственных доменов (issuer, wildcard, срок) — Nuclei `ssl`/`ssl-issuer`.
- Нужно понять, чем заменить Lynis на Windows — см. «Альтернативы Lynis на Windows».

## Когда НЕ применять

- Аудит кода приложения, поиск логических дефектов → `bug-hunter`.
- Полный OWASP-разбор веб-периметра → `web-perimeter-owasp-audit`.
- Проверка зависимостей и supply-chain → `repo-scan`, `bug-hunter`.

## Жёсткие правила (никогда не нарушать)

1. **Только свои системы.** Сканировать разрешено: `127.0.0.1` и локальные порты, а также наши собственные приложения (`task-bus.spru.run`, `nabor-miniapp.spru.run`, `kontrakt-mog.spru.site`). Любой чужой хост, IP из интернета, чужая площадка — запрещено, даже «для теста».
2. **Никаких эксплойтов и разрушающих шаблонов.** Запрещены теги `dos`, `fuzz`, `intrusive`, `brute-force`, `headless`, `rce`, `sqli`, `xss`, `ssrf`, а также категории `http/fuzzing`, `http/default-logins`, `http/token-spray`, `http/credential-stuffing`, `dast`, `headless`.
3. **Никаких регистраций, API-ключей, покупок и подписок** без явного «да» Алексея. ProjectDiscovery Cloud (`-pd`) не используем — у нас нет ключа и он не нужен.
4. **Никакой телеметрии наружу.** Nuclei запускаем с `-no-stdin` (отключает отправку результатов в облако PDCP), `-ni` (без Interactsh/OAST), `-duc` (без проверки обновлений).
5. **Секреты не печатать.** Значения токенов, ключей и паролей в логи, отчёты и переписку не выводить.
6. **Ничего чужого не менять.** Файлы и процессы вне `C:\Tools\secscan` не трогать без явной команды.
7. **Сомнение → не запускать.** Зафиксировать, что не выполнено, и спросить.

## Инструменты и установка

| Инструмент | Лицензия | Цена | Windows | Куда уходят данные | Что нужно |
|---|---|---|---|---|---|
| RustScan | GPL-3.0 | $0 | да, официальный релиз `x86_64-windows-rustscan.zip` | наружу ничего (скан локальный, без телеметрии) | ничего, без ключей |
| Nuclei | MIT | $0 | да, официальный релиз `nuclei_*_windows_amd64.zip` | только к целям скана; без `-pd`/`-no-stdin` — ничего в облако; шаблоны обновляются с GitHub | ничего, без ключей |
| Lynis | GPL-3.0 | $0 | **нет** — Linux/macOS/UNIX | ничего (локальный аудит) | Linux/macOS + права админа |

Установлены на ноутбуке (30.12.2026): `C:\Tools\secscan\rustscan\rustscan.exe` (4.0.1), `C:\Tools\secscan\nuclei\nuclei.exe` (v3.11.1), шаблоны в `C:\Users\<user>\nuclei-templates` (14 933 шаблона), безопасный конфиг `C:\Tools\secscan\config\nuclei-secure-config.yaml`, отчёты в `C:\Tools\secscan\reports`.

## Как пользоваться

### RustScan — свои локальные порты

```powershell
C:\Tools\secscan\rustscan\rustscan.exe -a 127.0.0.1 -p 18789,18790,18791,8000 -b 5000 --no-banner --scripts none
```

Полный диапазон (только свой localhost, ~20 c):

```powershell
C:\Tools\secscan\rustscan\rustscan.exe -a 127.0.0.1 -p 1-65535 -b 5000 --no-banner --scripts none
```

Важно (RustScan 4.x): адрес передаётся флагом `-a`, а не позиционным аргументом; `--ulimit` работает только на Unix, на Windows — `-b` (размер батча). Nmap не установлен, поэтому используется `--scripts none` — скан идёт без Nmap-скриптов.

Готовый скрипт с проверкой результата: `scripts/rustscan-local.ps1`.

### Nuclei — только свои облачные приложения

```powershell
C:\Tools\secscan\nuclei\nuclei.exe `
  -u https://task-bus.spru.run -u https://nabor-miniapp.spru.run -u https://kontrakt-mog.spru.site `
  -t "C:\Users\<user>\nuclei-templates\http\exposures" `
  -t "C:\Users\<user>\nuclei-templates\http\technologies" `
  -t "C:\Users\<user>\nuclei-templates\ssl" `
  -t "C:\Users\<user>\nuclei-templates\http\miscellaneous" `
  -config C:\Tools\secscan\config\nuclei-secure-config.yaml `
  -no-stdin -ni -duc -silent -o C:\Tools\secscan\reports\findings.txt -jsonl -o C:\Tools\secscan\reports\findings.jsonl
```

Запрещённые теги в конфиге исключены (`intrusive`, `dos`, `fuzz`, `brute-force`, `headless`, `rce`, `sqli`, `xss`, `ssrf`, `token-spray`, `credential-stuffing`, `default-logins`, `fuzzing`, `oast`).

Готовый скрипт: `scripts/nuclei-safe-scan.ps1`.

## Альтернативы Lynis на Windows

1. **Не ставить Lynis.** Нет Windows-сборки, нет WSL-дистрибутива на ноутбуке, а Docker не установлен. Lynis остаётся справочным чек-листом hardening.
2. **Уже есть в банке навыков** — не дублировать: `security-and-hardening` (модель угроз, STRIDE, границы доверия), `agent-security-hardening`, `skill-security-audit`, `audit-site`, `web-perimeter-owasp-audit`, `bug-hunter`.
3. **Если нужен именно hardening ОС** — предложить Алексею: поставить WSL2-дистрибутив (нужны права админа и перезагрузка) и запускать Lynis внутри, либо разово провести аудит на сервере Linux через SSH.

## Проверка результатов

- RustScan: открытый порт — это факт, не уязвимость. Дальше решаем: закрыть, привязать к `127.0.0.1`, спрятать за reverse-proxy.
- Nuclei: находки уровня `info` (openapi, robots, tech-detect, ssl-issuer, rdap) — это описание поверхности, а не дыра. Уровень `critical/high` — разбирать индивидуально, с ручной проверкой, без автоприменения.
- Любая находка = кандидат в отчёт или в «да» Алексею, а не автофикс.
