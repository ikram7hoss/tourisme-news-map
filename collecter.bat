@echo off
REM Lance une collecte RSS (utilisé par le Planificateur de tâches Windows)
cd /d "%~dp0"
venv\Scripts\python.exe manage.py collecter >> collecte.log 2>&1
