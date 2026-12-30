# nuclei-safe-scan.ps1 — Nuclei ТОЛЬКО по нашим собственным облачным приложениям,
# безопасными неинвазивными шаблонами. Без облака PDCP, без Interactsh, без обновлений.
# Использование: powershell -NoProfile -ExecutionPolicy Bypass -File nuclei-safe-scan.ps1
$ErrorActionPreference = 'Continue'

$exe   = 'C:\Tools\secscan\nuclei\nuclei.exe'
$cfg   = 'C:\Tools\secscan\config\nuclei-secure-config.yaml'
$rep   = 'C:\Tools\secscan\reports'
$tpl   = Join-Path $env:USERPROFILE 'nuclei-templates'

if (-not (Test-Path $exe)) { Write-Output 'NUCLEI_NOT_INSTALLED'; exit 1 }
New-Item -ItemType Directory -Force -Path $rep | Out-Null

# Только наши хосты. Чужие — запрещены.
$targets = @(
  'https://task-bus.spru.run',
  'https://nabor-miniapp.spru.run',
  'https://kontrakt-mog.spru.site'
)

# Только неинвазивные категории: экспозиции, стек, TLS, разное, заголовки.
$templates = @(
  (Join-Path $tpl 'http\exposures'),
  (Join-Path $tpl 'http\technologies'),
  (Join-Path $tpl 'ssl'),
  (Join-Path $tpl 'http\miscellaneous'),
  (Join-Path $tpl 'http\global-matchers')
) | Where-Object { Test-Path $_ }

if ($templates.Count -eq 0) { Write-Output 'NO_TEMPLATES_FOUND'; exit 1 }

$args = @()
foreach ($t in $targets) { $args += @('-u', $t) }
foreach ($t in $templates) { $args += @('-t', $t) }
$args += @(
  '-config', $cfg,
  '-no-stdin',   # не отправлять результаты в облако PDCP
  '-ni',         # без Interactsh/OAST
  '-duc',        # без проверки обновлений
  '-silent',
  '-o', (Join-Path $rep 'nuclei-findings.txt'),
  '-jsonl',
  '-o', (Join-Path $rep 'nuclei-findings.jsonl')
)

Write-Output '--- TARGETS ---'
$targets | ForEach-Object { Write-Output $_ }
Write-Output '--- TEMPLATE DIRS ---'
$templates | ForEach-Object { Write-Output $_ }
Write-Output '--- RUN ---'
& $exe @args 2>&1 | Tee-Object -FilePath (Join-Path $rep 'nuclei-run.log')
Write-Output '--- DONE ---'
