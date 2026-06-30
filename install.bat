@echo off
echo APC mini -> grandMA2 Bruecke: Installation...
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Python wurde nicht gefunden.
    echo Bitte Python von https://www.python.org/downloads/ installieren
    echo und dabei "Add python.exe to PATH" anhaaken.
    pause
    exit /b 1
)

echo Installiere Abhaengigkeiten...
pip install -e . --quiet
if errorlevel 1 (
    echo.
    echo FEHLER: Installation fehlgeschlagen.
    echo Bitte Fehlermeldung oben pruefen.
    pause
    exit /b 1
)

echo.
echo Installation erfolgreich!
echo.
echo Naechster Schritt: start.bat doppelklicken, um die Bruecke zu starten.
echo.
pause
