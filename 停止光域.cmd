@echo off
chcp 65001 >nul
cd /d "%~dp0"
python scripts\run_local.py --stop
if errorlevel 1 pause
