@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    python -m venv .venv
) else (
    py -3 -m venv .venv
)
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install --upgrade pip
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
if not exist .env copy .env.example .env >nul
 echo Setup completed. Edit .env with your API credentials, then run run.bat.
pause
exit /b 0
:fail
echo Setup failed. Check Python installation and internet connection.
pause
exit /b 1
