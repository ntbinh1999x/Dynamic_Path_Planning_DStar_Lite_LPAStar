@echo off
cd /d "%~dp0"
echo === Dynamic Path Planning - Khoi tao Python ===
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>nul
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3.12 -m venv .venv
    if errorlevel 1 python -m venv .venv
  )
)
if not exist ".venv\Scripts\python.exe" goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo Loi: kiem tra Python, ket noi Internet va noi dung loi ben tren.
pause
exit /b 1
