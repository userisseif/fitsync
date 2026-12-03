@echo off
cd /d "%~dp0"
if not exist .env (
  echo Please copy .env.example to .env and enter your Supabase connection string first.
  pause
  exit /b 1
)
py -m pip install -r requirements.txt
if errorlevel 1 (pause & exit /b 1)
py manage.py migrate
if errorlevel 1 (pause & exit /b 1)
echo Create your manager login now:
py manage.py createsuperuser
pause
