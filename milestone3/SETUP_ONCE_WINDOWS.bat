@echo off
cd /d "%~dp0"
if not exist ".env" (
  echo Copy .env.example to .env and enter your own private Supabase connection details.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  py -3.13 -m venv .venv
  if errorlevel 1 (
    echo Python 3.13 is required for this Windows setup. Install Python 3.13 first.
    pause
    exit /b 1
  )
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (pause & exit /b 1)
".venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 (pause & exit /b 1)
echo Create your manager login:
".venv\Scripts\python.exe" manage.py createsuperuser
pause
