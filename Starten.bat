@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
if not exist ".venv\Scripts\python.exe" (
    echo Bitte zuerst Installieren.bat ausfuehren.
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m fundspace.storage.migration
if errorlevel 1 (
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m streamlit run "src\fundspace\app.py" --server.address 127.0.0.1 --browser.gatherUsageStats false
pause
