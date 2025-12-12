@echo off
REM Verify Cloudflare Tunnel setup

echo.
echo ======================================================
echo  Tunnel Setup Verification
echo ======================================================
echo.

python verify_tunnel.py

if errorlevel 1 (
    echo.
    echo Some checks failed. See above for fixes.
    pause
    exit /b 1
)

echo.
pause
