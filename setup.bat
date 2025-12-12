@echo off
REM Setup Cloudflare Tunnel and Spotify credentials
REM Run this first to configure everything

echo.
echo ======================================================
echo  Spotify Flask App - Cloudflare Tunnel Setup
echo ======================================================
echo.

python setup_tunnel.py

if errorlevel 1 (
    echo.
    echo Failed to setup tunnel. Check errors above.
    pause
    exit /b 1
)

echo.
echo ======================================================
echo  Setup Complete!
echo ======================================================
echo.
echo Next: Run "start_app.bat" to launch Flask + Tunnel
pause
