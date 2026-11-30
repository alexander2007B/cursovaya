@echo off
cd /d "%~dp0"
py -3.12 scripts\local.py
set RESULT=%errorlevel%
pause
exit /b %RESULT%
