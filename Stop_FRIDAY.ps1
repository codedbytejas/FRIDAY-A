Set-Location $PSScriptRoot

Write-Host "Stopping FRIDAY..." -ForegroundColor Cyan

if (-not (Test-Path "friday-processes.json")) {
    Write-Host "No saved FRIDAY session found."
    exit
}

$session = Get-Content "friday-processes.json" -Raw |
    ConvertFrom-Json

$services = @(
    @{
        Name = "Frontend"
        Id = $session.frontend
        Started = $session.frontendStarted
    },
    @{
        Name = "Backend"
        Id = $session.backend
        Started = $session.backendStarted
    }
)

$failed = $false

foreach ($service in $services) {
    $process = Get-Process -Id $service.Id `
        -ErrorAction SilentlyContinue

    if ($process -and
        $process.StartTime.ToString("o") -eq $service.Started) {

        taskkill.exe /PID $service.Id /T /F

        if ($LASTEXITCODE -eq 0) {
            Write-Host "$($service.Name) stopped."
        } else {
            $failed = $true
            Write-Host "Could not stop $($service.Name)."
        }
    } else {
        Write-Host "$($service.Name) session not found."
    }
}

if (-not $failed) {
    Remove-Item "friday-processes.json"
    Write-Host "FRIDAY shutdown completed." `
        -ForegroundColor Green
}