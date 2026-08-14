@echo off
rem Build a standalone EXE of the Firmware Extractor GUI.
cd /d "%~dp0"

where py >nul 2>nul && set "PY=py" || set "PY=python"

echo ==^> Installing PyInstaller...
%PY% -m pip install --upgrade wheel pyinstaller

echo ==^> Building EXE (onefile, windowed)...
%PY% -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "FirmwareExtractor" ^
  --add-data "repo;repo" ^
  --add-data "setup_wsl.bat;." ^
  --add-data "setup_wsl.sh;." ^
  firmware_gui.py

if errorlevel 1 (
    echo Build FAILED.
    pause
    exit /b 1
)

echo.
echo ==^> Done. Executable at:  dist\FirmwareExtractor.exe
pause