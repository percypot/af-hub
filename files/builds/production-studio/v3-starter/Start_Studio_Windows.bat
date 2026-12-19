@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
where py >nul 2>nul
if not errorlevel 1 (
  py -3 -m venv .venv
) else (
  python -m venv .venv
)
if errorlevel 1 goto failed
:install
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" studio_server.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo.
echo Setup failed. Install Python 3.10 to 3.13 from python.org, then try again.
echo If port 8765 is in use, run studio_server.py with --port 8766.
pause
exit /b 1
