@echo off
cd /d "%~dp0"
if not exist .env (
  echo Please copy .env.example to .env and configure it first.
  pause
  exit /b 1
)
py manage.py runserver
pause
