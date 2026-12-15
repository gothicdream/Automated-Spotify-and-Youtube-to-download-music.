@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    echo Run setup.bat first.
    pause
    exit /b 1
)
.venv\Scripts\python.exe download_audio.py
set RESULT=%ERRORLEVEL%
pause
exit /b %RESULT%
