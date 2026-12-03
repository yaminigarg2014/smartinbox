@echo off
REM SmartInbox - put 40 SYNTHETIC emails into your TEST Gmail inbox (optional).
REM Run connect_gmail.bat first.
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :nosetup
".venv\Scripts\python.exe" -m smartinbox.seed_test_inbox --count 40
echo.
pause
exit /b 0

:nosetup
echo [ERROR] Setup has not been run yet. Double-click setup_windows.bat first.
pause
exit /b 1
