@echo off
rem Starts Age of India on this computer: a small local web server, then the browser.
cd /d "%~dp0"
set PORT=8000
where py >nul 2>nul && (start "" http://localhost:%PORT%/ & py -3 -m http.server %PORT% & goto :eof)
where python >nul 2>nul && (start "" http://localhost:%PORT%/ & python -m http.server %PORT% & goto :eof)
start "" http://localhost:%PORT%/
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\serve.ps1" -Port %PORT%
