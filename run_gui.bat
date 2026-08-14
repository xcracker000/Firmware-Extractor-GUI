@echo off
rem Launches the Firmware Extractor GUI.
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo Python not found. Install it from https://www.python.org/downloads/
    pause
    exit /b 1
)
python firmware_gui.py
