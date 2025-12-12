@echo off
REM Start Flask app + Cloudflare Tunnel

echo.
echo ======================================================
echo  Starting Spotify Flask App + Cloudflare Tunnel
echo ======================================================
echo.

python start_tunnel.py

if errorlevel 1 (
    echo.
    echo Error starting services
    pause
    exit /b 1
)
