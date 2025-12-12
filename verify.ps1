#!/usr/bin/env powershell
# Verify setup

Write-Host ""
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "  Tunnel Setup Verification" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

python verify_tunnel.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Some checks failed. See above for fixes." -ForegroundColor Red
    exit 1
}
