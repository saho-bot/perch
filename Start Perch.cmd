@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
where py >nul 2>&1
if errorlevel 1 (
  python -m venv .venv || goto fail
) else (
  py -3 -m venv .venv || goto fail
)
:install
if exist ".venv\perch-ready-010" goto launch
".venv\Scripts\python.exe" -m pip install . || goto fail
type nul > ".venv\perch-ready-010"
:launch
start "" ".venv\Scripts\pythonw.exe" -m perch
exit /b 0
:fail
echo Install Python 3.11 to 3.14 and check your internet connection.
pause
exit /b 1
