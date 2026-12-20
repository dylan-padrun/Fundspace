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
echo Die Installation konnte nicht abgeschlossen werden. Schliesse laufende Fundspace-Fenster und versuche es erneut. Falls der Fehler wieder auftritt, kopiere die Meldung oberhalb dieser Zeile.
pause
exit /b 1
