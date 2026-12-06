@echo off
rem Startet die Oberflaeche von Roboter-Studio im Browser (nur Simulation).
cd /d "%~dp0"
if not exist node_modules call npm install
call npm run dev -- --open
