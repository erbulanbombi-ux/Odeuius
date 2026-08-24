$ErrorActionPreference = "Stop"
$running = Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
    Where-Object { $_.CommandLine -like '*my-hermes-agent*bot.py*' }

if (-not $running) {
    Write-Host "Telegram bot is not running."
    exit 0
}

$running | ForEach-Object {
    Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
}
Write-Host "Stopped Telegram bot process(es)."
