# OpenWakeWord Trainer WebUI launcher
# Press Ctrl+C to stop the server (no prompt)
# Prefers .venv312 (Python 3.12 + CUDA PyTorch) when present for GPU support.

Write-Host "Starting OpenWakeWord Trainer WebUI..." -ForegroundColor Cyan
Write-Host "(Press Ctrl+C to stop the server)" -ForegroundColor Gray
Write-Host ""

$root = $PSScriptRoot
$venv312Python = Join-Path $root ".venv312\Scripts\python.exe"
$venv312Activate = Join-Path $root ".venv312\Scripts\Activate.ps1"
$venvActivate = Join-Path $root ".venv\Scripts\Activate.ps1"
$venvPython = Join-Path $root ".venv\Scripts\python.exe"

# Prefer .venv312 when present (has PyTorch CUDA on Python 3.12)
if (Test-Path $venv312Python) {
    Write-Host "Using virtual environment: .venv312 (Python 3.12, GPU/CUDA)" -ForegroundColor Green
    if (Test-Path $venv312Activate) { & $venv312Activate }
    $pythonCmd = $venv312Python
} elseif (Test-Path $venvPython) {
    Write-Host "Using virtual environment: .venv" -ForegroundColor Green
    if (Test-Path $venvActivate) { & $venvActivate }
    $pythonCmd = $venvPython
} else {
    $pythonCmd = "python"
}

try {
    & $pythonCmd -m streamlit run app.py
} catch {
    # Silently catch Ctrl+C
}

Write-Host ""
Write-Host "Server stopped." -ForegroundColor Yellow
