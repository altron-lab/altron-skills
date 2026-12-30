#!/bin/sh
# Метаданные файла через ExifTool (Linux/macOS). Данные никуда не уходят.
# Использование: sh exif_report.sh ./photo.jpg
set -e
if [ -z "$1" ]; then
  echo "usage: sh exif_report.sh <file>" >&2
  exit 1
fi
exec exiftool -a -u -G1 -s "$1"
