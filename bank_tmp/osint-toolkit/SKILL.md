---
name: osint-toolkit
description: >-
  Практика работы с OSINT-инструментами: Sherlock, Shodan, Maltego, ExifTool, Google Earth, Wayback Machine, SpiderFoot — лицензии, цены, куда уходят данные, установка на Windows и Linux, готовые локальные скрипты. Использовать, когда нужно выбрать или запустить инструмент сбора открытых данных, снять метаданные с файла, проверить архивную версию сайта или подготовить OSINT-инструменты к установке. Методология расследования — в навыке osint-investigation.
---

# osint-toolkit

## Назначение

Рабочая рукопика по инструментам сбора открытых данных: что бесплатно, что требует ключа или оплаты, что уходит наружу, как поставить локально на Windows и Linux, и как пользоваться без нарушения закона и чужих прав.

Этот навык — про **инструменты и их эксплуатацию**. Методика расследования, журнал улик, проверка гипотез и отчётность — в навыке `osint-investigation`. Дублировать его не нужно: здесь только то, чего там нет — конкретные утилиты, команды, лицензии, цены, потоки данных.

## Когда применять

- Нужно снять метаданные с фото/видео/документа (ExifTool) — локально, без отправки наружу.
- Нужно проверить, какие версии страницы сайта сохранил архив (Wayback CDX API).
- Нужно понять, стоит ли брать платный ключ Shodan или SpiderFoot HX / Maltego.
- Нужно поднять набор OSINT-инструментов на ноутбуке или в облаке.
- Нужно проверить, куда уходят данные при работе того или иного инструмента.

## Когда НЕ применять

- Нужна методика расследования и ведение улик → `osint-investigation`.
- Нужны факты по теме из открытого веба → `web-search`, `news-search`.
- Нужен разбор своего сайта/сервера → `web-perimeter-owasp-audit`.

## Жёсткие правила (никогда не нарушать)

1. **Только публичные данные.** Никаких обходов доступа, авторизаций, утечек, брутфорса, скрейпинга закрытых зон.
2. **Никакого трекинга людей по слитым базам** (email/phone/credential dumps, утечки данных). Только то, что человек сам опубликовал.
3. **Никаких покупок, регистраций и согласий без явного «да» Алексея.** Регистрация на Shodan/Maltego/SpiderFoot HX = покупка/аккаунт → сначала спросить.
4. **Никаких данных наружу без согласия.** Проверяй, куда уходит запрос (IP, nickname, домен), и предупреждай пользователя.
5. **Не идентифицировать частных лиц по лицу, адресу, кругу общения.** Приватность третьих лиц — ограничение, а не цель.
6. **Соблюдать лицензии и ToS.** Maltego, Shodan, Google Earth — коммерческие условия, их нельзя чинить «бесплатно» скриптом.
7. Сомнение → не запускать. Зафиксировать, что не выполнено, и спросить.

## Карточки инструментов

| Инструмент | Лицензия | Цена | Локально? | Куда уходят данные | Ключ/аккаунт |
|---|---|---|---|---|---|
| Sherlock | MIT | $0 | да (Python 3.9–3.x) | никнейм и IP каждому проверяемому сайту (400+ соцсетей) | не нужен |
| ExifTool | Artistic License 1.0 / GPL-1.0+ (двойная) | $0 | да, офлайн | **никуда**, работает по файлу | не нужен |
| Wayback Machine | публичный сервис, данные CC | $0 | только запрос к CDX API | URL, который ищем, → archive.org | не нужен (лимит ~полворота) |
| Google Earth | проприетарный, бесплатный клиент | $0 | клиент да | запросы и панорамы → Google | нужен аккаунт Google для части функций |
| SpiderFoot (open source) | MIT | $0 | да | зависит от модулей; без ключей — только публичные сайты | не нужен (ключи опциональны) |
| SpiderFoot HX | коммерческий (Intel 471) | по запросу | нет, облако | всё в облаке Intel 471 | аккаунт + оплата |
| Shodan | коммерческий сервис, API по подписке | Free API $0; Membership $49 разово; Freelancer $69/мес | запросы извне | ваш IP, целевые хосты → Shodan | **нужен API-ключ** (регистрация) |
| Maltego | проприетарный (closed source) | Basic €0 (200 кредитов/мес); Entry €3000/год; Pro €7500/год | клиент да, данные — их облако | график и запросы → Maltego | нужен аккаунт Maltego |

Подробности и ссылки: `references/instruments.md`. Лицензии и цены проверены 30.12.2026.

## Локальные помощники (готовые, без внешних зависимостей)

В `scripts/` лежат три файла, работающие офлайн или через один публичный API:

- `scripts/exif_report.ps1` — метаданные файла на Windows (`exiftool -a -u -G1 -s <файл>`).
- `scripts/exif_report.sh` — то же на Linux/macOS.
- `scripts/wayback_cdx.py` — список архивных снимков URL через CDX API (Python 3, только stdlib, без ключа).

Запуск (Windows):

```powershell
C:\Tools\osint\exiftool\exiftool-13.71_64\exiftool.exe -a -u -G1 -s C:\путь\фото.jpg
```

Запуск (Linux):

```bash
exiftool -a -u -G1 -s photo.jpg
```

Архивные снимки:

```bash
python scripts/wayback_cdx.py example.com
```

## Установка: Windows (ноутбук, без ключей)

1. **ExifTool** — портативный, ничего не ставит в систему:
   ```powershell
   New-Item -ItemType Directory -Force C:\Tools\osint | Out-Null
   curl.exe -L -o C:\Tools\osint\exiftool.zip "https://sourceforge.net/projects/exiftool/files/exiftool-13.71_64.zip/download"
   Expand-Archive C:\Tools\osint\exiftool.zip -DestinationPath C:\Tools\osint\exiftool -Force
   Remove-Item C:\Tools\osint\exiftool.zip
   & "C:\Tools\osint\exiftool\exiftool-13.71_64\exiftool.exe" -ver
   ```
   Папку `exiftool_files` двигать нельзя — она идёт рядом с exe.
2. **Sherlock** — в отдельный venv, чтобы не трогать системный Python:
   ```powershell
   py -m venv C:\Tools\osint\venv-sherlock
   C:\Tools\osint\venv-sherlock\Scripts\python.exe -m pip install --upgrade pip
   C:\Tools\osint\venv-sherlock\Scripts\python.exe -m pip install sherlock-project
   C:\Tools\osint\venv-sherlock\Scripts\sherlock.exe --help
   ```
3. **SpiderFoot (open source)**:
   ```powershell
   git clone --branch v4.0 --depth 1 https://github.com/smicallef/spiderfoot.git C:\Tools\osint\spiderfoot
   py -m venv C:\Tools\osint\venv-spiderfoot
   C:\Tools\osint\venv-spiderfoot\Scripts\python.exe -m pip install -r C:\Tools\osint\spiderfoot\requirements.txt
   C:\Tools\osint\venv-spiderfoot\Scripts\python.exe C:\Tools\osint\spiderfoot\sf.py -l 127.0.0.1:5001
   ```
   Веб-интерфейс: `http://127.0.0.1:5001`. Слушать только localhost.
   Проверено 30.12.2026 на Windows: `requirements.txt` v4.0 требует `cryptography<4`, `lxml<5`, `pyOpenSSL<22` — на Python 3.12 они не собираются (`build_ext ... cython_sources`). Рабочий вариант — отдельный Python 3.11 (`winget install --id Python.Python.3.11 -e --scope user --silent`) и venv на нём; `pyyaml<6` из requirements.txt тоже ставится с wheels только начиная с 6.x, поэтому ставь `pyyaml>=6` последней командой поверх `pip install -r requirements.txt`.

## Установка: Linux

```bash
# ExifTool (Debian/Ubuntu)
sudo apt-get install -y libimage-exiftool-perl
# или: sudo perl -MCPAN -e 'install Image::ExifTool'

# Sherlock
python3 -m venv ~/tools/venv-sherlock
~/tools/venv-sherlock/bin/pip install sherlock-project
~/tools/venv-sherlock/bin/sherlock --help

# SpiderFoot (open source, MIT)
git clone --branch v4.0 --depth 1 https://github.com/smicallef/spiderfoot.git ~/tools/spiderfoot
cd ~/tools/spiderfoot && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python sf.py -l 127.0.0.1:5001
# если сборка падает (cryptography<4 / pyyaml<6) — нужен Python 3.10–3.11 и pip install "pyyaml>=6"

# theHarvester (GPL-2.0) — из исходников, аккаунты не нужны
git clone https://github.com/laramies/theHarvester.git ~/tools/theHarvester
cd ~/tools/theHarvester && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Что требует «да» Алексея

- Регистрация на Shodan и получение API-ключа (бесплатно, но это аккаунт с привязкой почты).
- Покупка Membership/Freelancer Shodan, Maltego Entry/Pro, SpiderFoot HX.
- Любой запуск Sherlock/Shodan/SpiderFoot-скана против **конкретного** человека или компании.
- Любая отправка найденных данных третьим лицам.

## Что уже есть у нас

- `osint-investigation` — методика (CC BY-SA 4.0, импорт из `affaan-m/ECC`). Не дублирует инструменты.
- В облаке Spru есть `web-search`, `web-fetch`, `browser`, `places_search` — они покрывают часть задач Wayback/Google Earth без установки.
- На ноутбуке (локальный Альтрон) проверено 30.12.2026: ExifTool 13.71 — `C:\Tools\osint\exiftool\exiftool-13.71_64\exiftool.exe`; Sherlock 0.16.2 — `C:\Tools\osint\venv-sherlock\Scripts\sherlock.exe`; SpiderFoot 4.0.0 — `C:\Tools\osint\spiderfoot\sf.py` на `C:\Tools\osint\venv-spiderfoot311` (Python 3.11.9).

## Источники

`references/instruments.md` — ссылки на официальные репозитории, страницы лицензий и цены с датой проверки.
