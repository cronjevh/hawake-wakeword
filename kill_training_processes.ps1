# Kill any lingering Python processes from wake word training (Piper workers + train.py).
# Run this if CPU stays at 100% after you stop training.
$venv = "hawake-wakeword\.venv"
$killed = 0
Get-CimInstance Win32_Process -Filter "name='python.exe'" | ForEach-Object {
    $cmd = $_.CommandLine
    if ($cmd -and $cmd -match [regex]::Escape($venv) -and ($cmd -match "piper|train\.py")) {
        Write-Host "Stopping PID $($_.ProcessId): $($cmd.Substring(0, [Math]::Min(80, $cmd.Length)))..."
        Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
        $killed++
    }
}
if ($killed -eq 0) {
    Write-Host "No hawake-wakeword training/Piper processes found."
} else {
    Write-Host "Stopped $killed process(es)."
}
