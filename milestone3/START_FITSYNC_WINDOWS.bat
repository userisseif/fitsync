@echo off
cd /d "%~dp0"
if not exist ".env" (
  echo Copy .env.example to .env and configure DATABASE_URL first.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP_ONCE_WINDOWS.bat first to install the environment.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
pause
