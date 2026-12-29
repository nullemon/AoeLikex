@echo off
rem Builds the Windows program with a double click. Needs Node.js (nodejs.org, the version marked LTS) and the internet, once. The result: dist\LegendsOfIndia-win\LegendsOfIndia.exe
cd /d "%~dp0"
where node >nul 2>nul || (echo Please install Node.js from https://nodejs.org first, the version marked LTS, then start this again. & pause & exit /b)
call npm ci || (echo The two small helpers could not be fetched. Is the internet there? & pause & exit /b)
node build.mjs || (echo It was not built. Please send a picture of this window. & pause & exit /b)
start "" "%~dp0..\..\dist\LegendsOfIndia-win"
pause
