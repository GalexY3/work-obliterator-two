@echo off
where pythonw.exe >nul 2>nul
if errorlevel 1 (
  echo Install Python 3 and add it to PATH, then run this launcher again.
  pause
  exit /b 1
)
start "" /min pythonw.exe "%~dp0tablero.py"
