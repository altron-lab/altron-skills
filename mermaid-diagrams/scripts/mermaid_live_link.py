#!/usr/bin/env python3
"""Заглушка: генератор ссылки mermaid.live.

Оригинальный скрипт (кодирование .mmd в pako-ссылку mermaid.live) не был
включён в импорт навыка. Запуск этого файла ничего не создаёт.

Что делать вместо этого:
  1. Открыть https://mermaid.live/edit в браузере.
  2. Вставить текст диаграммы из .mmd в редактор.
  3. Скачать PNG/SVG оттуда же.

Для локальной сборки .mmd -> PNG используй mmdc (npm i -g @mermaid-js/mermaid-cli)
вместе с scripts/puppeteer-config.json:
  mmdc -p scripts/puppeteer-config.json -i diagram.mmd -o diagram.png
"""
import sys

print(__doc__)
sys.exit(1)
