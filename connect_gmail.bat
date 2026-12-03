@echo off
REM SmartInbox - sign in ONCE with your separate TEST Gmail account.
REM Needs credentials.json (see docs\GOOGLE_SETUP.md) and SMARTINBOX_TEST_ACCOUNT in .env
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :nosetup
".venv\Scripts\python.exe" -m smartinbox.gmail_auth
echo.
pause
exit /b 0

:nosetup
echo [ERROR] Setup has not been run yet. Double-click setup_windows.bat first.
pause
exit /b 1
