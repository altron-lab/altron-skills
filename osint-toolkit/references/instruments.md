# Инструменты: лицензии, цены, ссылки (проверено 30.12.2026)

## Sherlock
- Репозиторий: https://github.com/sherlock-project/sherlock — MIT.
- PyPI: https://pypi.org/project/sherlock-project/ — версия 0.16.2, MIT, Python 3.9–3.x (<4.0).
- Локально: да. Данные: никнейм отправляется проверяемым сайтам (400+ соцсетей); ваш IP виден им. Ключ не нужен.
- Правило: только публичные страницы, без приватных данных; не применять к людям без явного согласия.

## ExifTool
- Официальный сайт: https://exiftool.org/ — Phil Harvey.
- Репозиторий зеркала: https://github.com/exiftool/exiftool.
- Лицензия: Artistic License 1.0 или GPL-1.0+ (двойная, бесплатна).
- Установка Windows (portable, exe включает Perl): https://exiftool.org/install.html — файлы лежат на SourceForge:
  https://sourceforge.net/projects/exiftool/files/exiftool-13.71_64.zip/download
- Данные: не уходят никуда, обработка локальная. Ключ не нужен.

## Shodan
- Тарифы: https://account.shodan.io/billing
  - Free API: $0 (базовый поиск, key по регистрации).
  - Membership: $49 разово (100 query credits/мес, 100 scan credits/мес, 16 мониторимых IP).
  - Freelancer: $69/мес (до 1 млн результатов/мес, 10 000 query credits, коммерческое использование).
  - Small Business: $359/мес; Corporate: $1099/мес; Enterprise — по запросу.
- Free API: `https://api.shodan.io/shodan/host/<ip>?key=<KEY>`. Rate limit: 1 запрос/сек.
- Данные: ваш IP и целевые хосты видны Shodan. **Ключ = регистрация → только после «да».**

## Maltego
- Цены: https://www.maltego.com/pricing/ — Basic €0 (Maltego Graph Community, 200 кредитов/мес), Entry €3000/год, Professional €7500/год, Enterprise — по запросу.
- Проприетарный, closed source. Нужна регистрация на maltego.com. Данные графика — в их облаке, часть модулей тянет коммерческие базы.
- Вердикт: не ставим, покупку не согласуем без явного «да».

## Google Earth
- https://earth.google.com/ — бесплатный клиент, проприетарный. Аккаунт Google нужен для «Мои карты», Street View и истории.
- Данные: запросы, панорамы, метки → Google. Альтернативы без аккаунта: OSM/Overpass, Mapillary (открытые лицензии).

## Wayback Machine
- https://web.archive.org/ ; CDX API: `https://web.archive.org/cdx/search/cdx?url=<URL>&output=json&limit=50` — без ключа.
- Бесплатно, данные публичны. Лимиты: публичный CDX ограничен по частоте запросов; при 429 — просто подождать.
- Локальный помощник: `scripts/wayback_cdx.py`.

## SpiderFoot
- Open source: https://github.com/smicallef/spiderfoot — MIT, стабильный релиз **v4.0**, Python 3.7+, 200+ модулей, большинство без API-ключей.
  ```bash
  wget https://github.com/smicallef/spiderfoot/archive/v4.0.tar.gz
  tar zxvf v4.0.tar.gz && cd spiderfoot-4.0
  pip3 install -r requirements.txt
  python3 ./sf.py -l 127.0.0.1:5001
  ```
- Коммерческий: **SpiderFoot HX** — управляемое облако, сайт spiderfoot.net перенаправляет на Intel 471; цены по запросу, аккаунт + подписка. Данные полностью в облаке вендора.
- Вердикт: для наших задач хватает open source; HX не нужен.

## theHarvester (дополнение, не из рилса)
- https://github.com/laramies/theHarvester — GPL-2.0. Сбор e-mail/доменов/хостов по поисковым системам. Ключи нужны только для платных API (Hunter, Shodan), базовый режим — без ключей.

## Уже установлено у нас
- Навык `osint-investigation` — методика OSINT (CC BY-SA 4.0). Инструменты не покрывает.
- На ноутбуке: `C:\Tools\osint\exiftool\...` (ExifTool), `C:\Tools\osint\venv-sherlock` (Sherlock), `C:\Tools\osint\spiderfoot` + venv (SpiderFoot, если поставлен).
