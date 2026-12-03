@echo off
REM ============================================================
REM  SmartInbox - one-time setup for Windows. Double-click me.
REM  Creates a private Python environment (.venv) and installs
REM  the packages listed in requirements.txt.
REM ============================================================
setlocal
cd /d "%~dp0"
echo.
echo ==========================================
echo   SmartInbox - one-time setup
echo ==========================================
echo.

REM --- 1. Find Python -------------------------------------------
set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys" >nul 2>nul && set "PY=python"
if not defined PY goto :nopython

%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 goto :oldpython
echo Found Python:
%PY% --version
echo.

REM --- 2. Create the private environment --------------------------
if exist ".venv\Scripts\python.exe" goto :install
echo Creating a private Python environment in the .venv folder...
%PY% -m venv .venv
if errorlevel 1 goto :venvfailed

:install
REM --- 3. Install packages ------------------------------------------
echo Installing packages. This takes 2 to 5 minutes the first time...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :pipfailed

REM --- 4. Personal settings file ------------------------------------
if not exist ".env" copy ".env.example" ".env" >nul
echo.
echo ==========================================
echo   SUCCESS - setup is complete.
echo   Next: double-click run_app.bat
echo ==========================================
echo.
pause
exit /b 0

:nopython
echo [ERROR] Python was not found on this computer.
echo   1. Download Python 3.12 from https://www.python.org/downloads/
echo   2. On the FIRST installer screen tick "Add python.exe to PATH".
echo   3. Close this window and double-click setup_windows.bat again.
pause
exit /b 1

:oldpython
echo [ERROR] Your Python is too old. SmartInbox needs Python 3.10 or newer.
echo Install Python 3.12 from https://www.python.org/downloads/ and run this again.
pause
exit /b 1

:venvfailed
echo [ERROR] Could not create the .venv folder.
echo Move the SmartInbox folder somewhere simple, for example Documents\smartinbox, and try again.
pause
exit /b 1

:pipfailed
echo.
echo [ERROR] Installing packages failed. Check your internet connection and see
echo "Troubleshooting" in README.md. You can safely run this file again.
pause
exit /b 1
