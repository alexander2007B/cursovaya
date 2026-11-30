@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto missing
.venv\Scripts\python.exe -m scripts.quality
set RESULT=%errorlevel%
pause
exit /b %RESULT%
:missing
echo Run 1_setup.bat first.
pause
exit /b 1
