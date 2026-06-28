@echo off
title HomeStream Server
echo.
echo  ==========================================
echo    HomeStream — Home Media Server
echo  ==========================================
echo.

cd /d "%~dp0"

echo  Starting server...
echo  Browse to: http://localhost:8000
echo.
echo  Press Ctrl+C to stop.
echo.

..\\.venv\\Scripts\\uvicorn main:app --host 0.0.0.0 --port 8000

pause
