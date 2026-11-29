# Start CareerPilot-AI locally on Windows.
# Run from the project root with: .\run_local.ps1

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

# Keep this project's dependencies isolated from other Python projects.
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Creating an isolated project environment..." -ForegroundColor Yellow
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        & $pyLauncher.Source -3 -m venv (Join-Path $projectRoot ".venv")
    } else {
        $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
        if (-not $pythonCommand) {
            throw "Python 3.10+ was not found. Install Python and add it to PATH."
        }
        & $pythonCommand.Source -m venv (Join-Path $projectRoot ".venv")
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create .venv. Check that Python 3.10+ is installed."
    }
}

$pythonExe = $venvPython
Write-Host "Checking project dependencies..." -ForegroundColor Yellow
& $pythonExe -m pip install -r (Join-Path $projectRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) {
    throw "Dependency installation failed. Read the pip error above and fix it before starting the app."
}

# Reuse an already-running CareerPilot API; otherwise start it in a separate window.
$apiReady = $false
try {
    $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 2
    if ($health.status -eq "ok") {
        $apiReady = $true
        Write-Host "CareerPilot API is already running." -ForegroundColor Green
    }
} catch {
    $apiReady = $false
}

if (-not $apiReady) {
    $quotedPython = "'" + $pythonExe.Replace("'", "''") + "'"
    $backendCommand = "& $quotedPython -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
    Start-Process -FilePath "powershell.exe" -ArgumentList @(
        "-NoExit",
        "-ExecutionPolicy", "Bypass",
        "-Command", $backendCommand
    ) -WorkingDirectory $projectRoot

    Write-Host "Waiting for the backend health check..." -ForegroundColor Yellow
    $deadline = (Get-Date).AddSeconds(40)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 1
        try {
            $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -TimeoutSec 2
            if ($health.status -eq "ok") {
                $apiReady = $true
                break
            }
        } catch {
            # Backend is still starting; retry until timeout.
        }
    }
}

if (-not $apiReady) {
    throw "Backend did not become healthy within 40 seconds. Check the separate backend PowerShell window for its error."
}

Write-Host "Backend healthy at http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "Starting Streamlit at http://localhost:8501" -ForegroundColor Green
& $pythonExe -m streamlit run ui/streamlit_app.py
