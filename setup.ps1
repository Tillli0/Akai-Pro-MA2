$ErrorActionPreference = "Stop"
$dest = "$env:USERPROFILE\Desktop\APC-MA2"
$zip  = "$env:TEMP\apc-ma2.zip"
$url  = "https://github.com/Tillli0/Akai-Pro-MA2/archive/refs/heads/claude/akai-apc-mini-ma2-mapping-tt95ea.zip"

Write-Host "Lade Dateien herunter..." -ForegroundColor Cyan
Invoke-WebRequest $url -OutFile $zip

Write-Host "Entpacke nach $dest ..." -ForegroundColor Cyan
Expand-Archive $zip $dest -Force
$inner = Get-ChildItem $dest -Directory | Select-Object -First 1
Move-Item "$($inner.FullName)\*" $dest -Force
Remove-Item $inner.FullName -ErrorAction SilentlyContinue

Write-Host "Installiere Python-Pakete..." -ForegroundColor Cyan
Set-Location $dest
pip install -e . --quiet

Write-Host ""
Write-Host "Fertig! Die Bruecke wird jetzt gestartet." -ForegroundColor Green
Write-Host "Naechstes Mal: Desktop-Ordner 'APC-MA2' -> start.bat doppelklicken." -ForegroundColor Yellow
Write-Host ""
python -m apc_ma2_bridge
