@echo off
cd /d "%~dp0"
py -3.12 scripts\local.py --setup
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements-test.txt
if errorlevel 1 goto failed
echo Setup completed.
pause
exit /b 0
:failed
echo Setup failed. Read the error above. Docker Desktop must be running.
pause
exit /b 1
