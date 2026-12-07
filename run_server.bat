@echo off
title All-In-One Free PDF Tools Server
cd /d "%~dp0"
echo ====================================================================
echo   Starting All-In-One Free PDF Tools Server (100% Free Unlimited)
echo   Local Address: http://127.0.0.1:5000
echo ====================================================================
echo.
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:5000
python app.py
pause
