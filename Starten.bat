@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
if not exist ".venv\Scripts\python.exe" (
    echo Bitte zuerst Installieren.bat ausfuehren.
    pause
    exit /b 1
)
.venv\Scripts\python.exe -m fundspace.web.start
pause
