@echo off
cd /d "%~dp0"
set "AA_TEST_DROPS=0"
set "AA_COUNT_WEBHOOK_EDITS=0"
py -3 -c "import pystray; from PIL import Image" >nul 2>&1
if errorlevel 1 (
 py -3 -m pip install pystray Pillow
 if errorlevel 1 (
  pause
  exit /b 1
 )
)
start "" pyw -3 tray.py
