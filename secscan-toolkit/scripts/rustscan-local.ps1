# rustscan-local.ps1 — сканирует ТОЛЬКО локальные порты (127.0.0.1) нашего стека.
# Безопасный по умолчанию: никаких чужих хостов. Никаких ключей, телеметрии нет.
# Использование: powershell -NoProfile -ExecutionPolicy Bypass -File rustscan-local.ps1 [-Full]
param([switch]$Full)

$ErrorActionPreference = 'Continue'
$rs = 'C:\Tools\secscan\rustscan\rustscan.exe'
if (-not (Test-Path $rs)) { Write-Output 'RUSTSCAN_NOT_INSTALLED'; exit 1 }

# Порты, которые мы дергаем (локальные сервисы Альтрона и локальный веб)
$ports = '18789,18790,18791,8000'

Write-Output '--- VERSION ---'
& $rs --version 2>&1

# На Windows RustScan 4.x: адрес задаётся через -a, лимит соединений — через -b
# (--ulimit поддерживается только на Unix-системах), Nmap не нужен.
if ($Full) {
  Write-Output '--- FULL RANGE 127.0.0.1 ---'
  & $rs -a 127.0.0.1 -p 1-65535 -b 5000 --no-banner --scripts none 2>&1
} else {
  Write-Output '--- SELECTED PORTS 127.0.0.1 ---'
  & $rs -a 127.0.0.1 -p $ports -b 5000 --no-banner --scripts none 2>&1
}
