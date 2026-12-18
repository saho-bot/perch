@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python connect.py
) else (
  py -3 connect.py
)
pause
