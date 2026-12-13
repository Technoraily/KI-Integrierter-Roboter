@echo off
rem Startet die J1-Testseite ueber einen lokalen Mini-Server (nur dieser PC, 127.0.0.1) und oeffnet sie im Browser.
rem Dieses Fenster offen lassen. Zum Beenden: Fenster schliessen.
cd /d "%~dp0"
echo J1-Testseite laeuft auf http://127.0.0.1:8777/j1_einfach.html
echo Dieses Fenster offen lassen. Zum Beenden das Fenster schliessen.
start "" "http://127.0.0.1:8777/j1_einfach.html"
python -m http.server 8777 --bind 127.0.0.1
