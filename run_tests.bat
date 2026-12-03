@echo off
REM SmartInbox - run the automated tests. Double-click me.
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :nosetup
echo Running the SmartInbox test suite. This takes about a minute...
".venv\Scripts\python.exe" -m pytest -q
echo.
pause
exit /b 0

:nosetup
echo [ERROR] Setup has not been run yet. Double-click setup_windows.bat first.
pause
exit /b 1
