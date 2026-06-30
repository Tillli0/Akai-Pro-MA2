@echo off
python -m apc_ma2_bridge
if errorlevel 1 (
    echo.
    echo Fehler beim Starten. Wurde install.bat bereits ausgefuehrt?
    pause
)
