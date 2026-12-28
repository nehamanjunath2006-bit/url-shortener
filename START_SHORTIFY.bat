@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    echo Install Python 3.10 or newer from python.org, then try again.
    pause
    exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 goto error
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
echo Open http://127.0.0.1:8000 in your browser.
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
if errorlevel 1 goto error
exit /b 0
:error
echo Setup or startup failed. See the message above.
pause
exit /b 1
