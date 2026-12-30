# Метаданные файла через ExifTool (Windows). Данные никуда не уходят.
# Использование: powershell -File exif_report.ps1 "C:\путь\файл.jpg"
param(
  [Parameter(Mandatory = $true)][string]$Path,
  [string]$ExifTool = "C:\Tools\osint\exiftool\exiftool-13.71_64\exiftool.exe"
)
if (-not (Test-Path $Path)) { Write-Error "Файл не найден: $Path"; exit 1 }
if (-not (Test-Path $ExifTool)) {
  $cmd = Get-Command exiftool -ErrorAction SilentlyContinue
  if (-not $cmd) { Write-Error "exiftool не найден. Укажите -ExifTool <путь>"; exit 1 }
  $ExifTool = $cmd.Source
}
& $ExifTool -a -u -G1 -s "$Path"
