@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
py -3 -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
echo Installation abgeschlossen.
pause
exit /b 0
:fail
echo Installation fehlgeschlagen. Bitte Python und Internetverbindung pruefen.
pause
exit /b 1
