@echo off
cd /d "%~dp0"
set "APP_SCRIPT=code\desktop_app.py"
if not exist "%APP_SCRIPT%" set "APP_SCRIPT=desktop_app.py"
if exist "venv\Scripts\pythonw.exe" (
    start "" .\venv\Scripts\pythonw.exe "%APP_SCRIPT%"
) else (
    start "" pythonw "%APP_SCRIPT%"
)
