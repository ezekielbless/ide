# Run Flask backend with zeek environment Python
$zeekPython = "C:\Users\LEGENDARY\Desktop\bombo\backend\zeek\Scripts\python.exe"

if (Test-Path $zeekPython) {
    Write-Host "Using zeek environment Python" -ForegroundColor Green
    & $zeekPython app.py
} else {
    Write-Host "Zeek Python not found at $zeekPython. Using default Python..." -ForegroundColor Yellow
    python app.py
}
