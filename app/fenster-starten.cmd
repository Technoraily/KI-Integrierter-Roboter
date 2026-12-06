@echo off
rem Startet Roboter-Studio im eigenen Fenster (Tauri). Der erste Start baut einige Minuten.
cd /d "%~dp0"
set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
if not exist node_modules call npm install
call npm run tauri dev
