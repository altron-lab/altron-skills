# Инструменты: подробности

Проверено 30.12.2026 по официальным репозиториям и GitHub API.

## RustScan

- Репозиторий: `bee-san/RustScan` (активен; `RustScan/RustScan` — тот же репозиторий).
- Лицензия: **GPL-3.0**. Цена: $0. Взятка/ключ не нужны.
- Релиз 4.0.1 (27.12.2026), Windows-ассет `x86_64-windows-rustscan.zip` (~2.6 МБ) + файл с SHA-256.
- Установлено: `C:\Tools\secscan\rustscan\rustscan.exe` (5 875 200 байт), версия 4.0.1.
- SHA-256 архива, скачанного на ноутбук: `1ed964316435aeb04b2ff18f29bacc819762103ee2b2e88ded048cbc103201af`.
- Данные наружу: **нет**. Скан только по адресу, который задан; телеметрии в бинарнике нет (проверено по строкам — только ссылки на документацию и TryHackMe/Discord).
- Что умеет: TCP-порт-скан, `--ulimit`, скриптовый режим (Lua/Rust), вывод `open`/`closed`/`filtered`.
- Минусы: только TCP, без UDP; без сервисных детектов (это задача Nuclei).

## Nuclei

- Репозиторий: `projectdiscovery/nuclei`. Лицензия: **MIT**. Цена: $0.
- Релиз v3.11.1 (08.08.2026), Windows-ассеты `nuclei_3.11.1_windows_amd64.zip` (46 МБ) и `..._windows_386.zip`.
- Установлено: `C:\Tools\secscan\nuclei\nuclei.exe` (144 920 576 байт), Nuclei Engine v3.11.1.
  - Конфиг: `C:\Users\<user>\AppData\Roaming\nuclei`
  - Кэш: `C:\Users\<user>\AppData\Local\nuclei`
  - PDCP-каталог: `C:\Users\<user>\.pdcp` (пуст — облако не используется)
- Шаблоны: `nuclei-templates` v10.5.5 (MIT, 13 640 ⭐), установлено 14 933 YAML-шаблона в `C:\Users\<user>\nuclei-templates`.
- SHA-256 архива nuclei: `bb6cb9ff8939b753f6fcab06fd30a15f5bc61d8382a597871334c007a85ff9d2`.
- Данные наружу: к целям скана; в облако ProjectDiscovery — только при `-pd`/ключе (у нас ключа нет). Шаблоны и версия обновляются с GitHub — это единственный исходящий трафик, если не отключить через `-duc`.
- Ключи/аккаунты: **не нужны**.
- Флаги безопасности: `-no-stdin` (выключает отправку результатов в PDCP), `-ni` (без Interactsh/OAST), `-duc` (без проверки обновлений), `-t` (явный список шаблонов), `-etags` (исключение тегов).

### Категории шаблонов и что мы исключаем

| Категория | Файлов | Использовали | Почему |
|---|---|---|---|
| `http/exposures` | 719 | да | открытые эндпоинты, admin-панели, забытые файлы |
| `http/technologies` | 1 221 | да | fingerprint стека (полезно для hardening) |
| `http/misconfiguration` | 1 040 | нет | часть шаблонов пробует авторизацию/интризивные действия |
| `ssl` | 5+ | да | issuer, wildcard, срок сертификата |
| `http/miscellaneous` | 55 | да | безобидные проверки |
| `http/global-matchers` | 3 | да | общие заголовки |
| `http/cves` | 4 943 | нет | уязвимости = риск автоэксплойта, оставляем на ручной разбор |
| `http/fuzzing` | 12 | нет | потенциально ломает сервис |
| `http/default-logins` | 370 | нет | перебор учёток |
| `http/token-spray` | 247 | нет | перебор токенов |
| `http/credential-stuffing` | 14 | нет | то же |
| `http/osint`, `http/javascript`, `http/takeovers`, `http/iot` | — | нет | вне задачи |

Опасные теги, которые исключены в конфиге: `dos` (99), `fuzz` (312), `intrusive` (749), `brute-force` (37), `headless` (242), `rce` (7 015), `sqli` (737), `xss` (1 515), `ssrf` (274).

## Lynis

- Репозиторий: `CISOfy/lynis`, 17 069 ⭐, последний push 20.11.2026. Лицензия: **GPL-3.0**. Цена: $0.
- Официально поддерживаются: AIX, FreeBSD, HP-UX, Linux, macOS, NetBSD, NixOS, OpenBSD, Solaris и другие UNIX-системы. **Windows в списке нет.**
- Нужны: Linux/macOS и права админа (для hardening-режима).
- На ноутбуке: не установлен. WSL есть (`wsl.exe`), но дистрибутив не установлен; Docker не установлен.
- Вывод: на Windows Lynis — только справочный чек-лист. Практическую замену дают навыки `security-and-hardening`, `agent-security-hardening`, `skill-security-audit`, `audit-site`, `web-perimeter-owasp-audit`, `bug-hunter` — они уже в банке.

## Что уже было в банке до нас (не дублируем)

| Навык | Что делает |
|---|---|
| `bug-hunter` | адверсарный аудит кода: triage → recon → Hunter → Skeptic → Referee |
| `audit-site` | аудит сайта/лендинга |
| `security-audit` | общий аудит безопасности |
| `skill-security-audit` | аудит самих навыков |
| `web-perimeter-owasp-audit` | OWASP-разбор веб-периметра |
| `security-and-hardening` | модель угроз, STRIDE, границы доверия, abuse cases |
| `agent-security-hardening` | hardening агентов и их окружения |
| `repo-scan` | bootstrap-указатель на внешний skill (пиннится по коммиту) |
| `dns-auth-audit` | аудит DNS-авторизации |

Вывод: `secscan-toolkit` (этот навык) добавляет ровно то, чего нет: **локальный скан портов** и **шаблонный скан наших облачных приложений** готовыми официальными бинарями.
