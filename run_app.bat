@echo off
REM SmartInbox - start the app. Double-click me.
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto :nosetup
echo.
echo Starting SmartInbox...
echo Your browser will open at http://localhost:8501 in a few seconds.
echo KEEP THIS WINDOW OPEN while you use the app. Close it to stop SmartInbox.
echo.
REM Open the browser after a short delay, once the app has started.
start "" /min cmd /c "timeout /t 6 /nobreak >nul & start http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app.py --server.headless true --server.port 8501
echo.
echo SmartInbox has stopped.
pause
exit /b 0

:nosetup
echo [ERROR] Setup has not been run yet. Double-click setup_windows.bat first.
pause
exit /b 1
