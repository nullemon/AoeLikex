@echo off
rem Starts Legends of India on this computer: a small local web server (tools/serve.py), then the browser. Without Python, Windows does it itself (tools/serve.ps1).
cd /d "%~dp0"
if not exist "%~dp0index.html" (echo Please unzip the whole folder first, then start play.bat again. & pause & exit /b)
rem Windows has a "python" that only opens the shop, so each one must first show that it works
py -3 -c "import http.server" >nul 2>nul && (py -3 tools\serve.py & goto done)
python -c "import http.server" >nul 2>nul && (python tools\serve.py & goto done)
start "" http://localhost:8000/
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\serve.ps1" -Port 8000
:done
if errorlevel 1 pause
