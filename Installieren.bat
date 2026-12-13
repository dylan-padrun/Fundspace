@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
py -3 -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m fundspace.design.font_setup
if errorlevel 1 echo Schriftbezug nicht vollstaendig. Fundspace verwendet Ersatzschriften.
echo Installation abgeschlossen.
pause
exit /b 0
:fail
echo Installation fehlgeschlagen. Bitte Python und Internetverbindung pruefen.
pause
exit /b 1
