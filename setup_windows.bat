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
REM Prefer the versions SmartInbox was tested on (3.13, 3.12), then any Python 3.
set "PY="
py -3.13 -c "import sys" <nul >nul 2>nul && set "PY=py -3.13"
if not defined PY py -3.12 -c "import sys" <nul >nul 2>nul && set "PY=py -3.12"
if not defined PY py -3 -c "import sys" <nul >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys" <nul >nul 2>nul && set "PY=python"
if not defined PY goto :nopython

%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)"
if errorlevel 1 goto :oldpython
REM The packages only come ready-made for 64-bit Intel/AMD Windows Python.
%PY% -c "import platform, sys; sys.exit(0 if platform.machine().upper() in ('AMD64', 'X86_64') and sys.maxsize > 2**32 else 1)"
if errorlevel 1 goto :wrongkind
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
REM --only-binary: use ready-made packages only, never try to compile them.
echo Installing packages. This takes 2 to 5 minutes the first time...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
".venv\Scripts\python.exe" -m pip install --only-binary=:all: -r requirements.txt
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
echo   1. Download Python 3.13 from https://www.python.org/downloads/windows/
echo      (choose "Windows installer (64-bit)").
echo   2. On the FIRST installer screen tick "Add python.exe to PATH".
echo   3. Close this window and double-click setup_windows.bat again.
pause
exit /b 1

:oldpython
echo [ERROR] Your Python is too old. SmartInbox needs Python 3.12 or newer.
echo Install Python 3.13 from https://www.python.org/downloads/windows/
echo (choose "Windows installer (64-bit)") and run this again.
pause
exit /b 1

:wrongkind
echo [ERROR] This Python is not the 64-bit Intel/AMD version, which SmartInbox needs.
echo Install Python 3.13 from https://www.python.org/downloads/windows/
echo and choose "Windows installer (64-bit)" - this also works on ARM laptops.
echo Then delete the .venv folder here, if there is one, and run this again.
pause
exit /b 1

:venvfailed
echo [ERROR] Could not create the .venv folder.
echo Move the SmartInbox folder somewhere simple, for example Documents\smartinbox, and try again.
pause
exit /b 1

:pipfailed
echo.
echo [ERROR] Installing packages failed.
echo   - Check your internet connection and run this file again.
echo   - If the message above says "No matching distribution", your Python version
echo     is not supported yet: install Python 3.13 from https://www.python.org/downloads/windows/
echo     ("Windows installer (64-bit)"), delete the .venv folder here, and run this again.
echo See "Troubleshooting" in README.md.
pause
exit /b 1
