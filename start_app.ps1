# Start Flask app + Cloudflare Tunnel

Write-Host ""
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "  Starting Spotify Flask App + Cloudflare Tunnel" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is available
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python not found. Install Python 3.8+ and add to PATH" -ForegroundColor Red
    exit 1
}

# Check if .env file exists
$envFile = Join-Path $PSScriptRoot ".env"
if (-not (Test-Path $envFile)) {
    Write-Host "Error: .env file not found!" -ForegroundColor Red
    Write-Host "Run './setup.ps1' first" -ForegroundColor Yellow
    exit 1
}

# Run start script
python start_tunnel.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Error starting services" -ForegroundColor Red
    exit 1
}
