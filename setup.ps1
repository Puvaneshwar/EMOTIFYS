# Setup Cloudflare Tunnel and Spotify credentials
# Run this first to configure everything

Write-Host ""
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "  Spotify Flask App - Cloudflare Tunnel Setup" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is available
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python not found. Install Python 3.8+ and add to PATH" -ForegroundColor Red
    exit 1
}

# Run setup script
python setup_tunnel.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Failed to setup tunnel. Check errors above." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "======================================================" -ForegroundColor Green
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "======================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next: Run './start_app.ps1' to launch Flask + Tunnel" -ForegroundColor Yellow
Read-Host "Press Enter to exit"
