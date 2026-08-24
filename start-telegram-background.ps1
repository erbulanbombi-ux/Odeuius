$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root ".venv\Scripts\python.exe"
$bot = Join-Path $root "my-hermes-agent\bot.py"
$state = Join-Path $root ".odeuius"
$stdout = Join-Path $state "telegram-bot.out.log"
$stderr = Join-Path $state "telegram-bot.err.log"

if (-not (Test-Path $python)) {
    throw "Virtual environment not found. Run .\setup.ps1 first."
}
if (-not (Test-Path $bot)) {
    throw "Telegram bot entry point not found: $bot"
}
New-Item -ItemType Directory -Force -Path $state | Out-Null
Remove-Item $stdout, $stderr -Force -ErrorAction SilentlyContinue

$running = Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
    Where-Object { $_.CommandLine -like '*my-hermes-agent*bot.py*' }
if ($running) {
    Write-Host "Telegram bot is already running (PID $($running[0].ProcessId))."
    exit 0
}

$process = Start-Process -FilePath $python -ArgumentList @($bot) -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr -PassThru
Write-Host "Telegram bot started in background (PID $($process.Id))."
Write-Host "Logs: $stdout and $stderr"
