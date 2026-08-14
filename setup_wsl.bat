@echo off
rem Runs setup_wsl.sh inside your default WSL2 Linux distribution.
setlocal

where wsl.exe >nul 2>nul
if errorlevel 1 (
    echo WSL is not installed. Run from an admin PowerShell:  wsl --install
    pause
    exit /b 1
)

echo.
echo  Checking default WSL distro...
wsl.exe echo "WSL is ready." || ( echo No Linux distro found. Run:  wsl --install -d Ubuntu  & pause & exit /b 1 )

echo.
echo  Running setup_wsl.sh inside WSL...
echo  (You may be asked for your Linux sudo password.)
echo.
wsl.exe bash -i -c "cd /mnt/c/Users/%USERNAME%/Desktop/oppo/Firmware_extractor && bash setup_wsl.sh"

echo.
echo  Done. You can now run 'python firmware_gui.py' on Windows.
pause