$ErrorActionPreference = 'Stop'
Write-Host "Waiting for SonarQube to start (this can take 1-3 minutes)..."

$maxAttempts = 60
$attempt = 0
$isReady = $false

while (-not $isReady -and $attempt -lt $maxAttempts) {
    try {
        $response = Invoke-RestMethod -Uri "http://localhost:9000/api/system/status" -ErrorAction Stop
        if ($response.status -eq 'UP') {
            $isReady = $true
            Write-Host "SonarQube is UP!"
        } else {
            Write-Host "Status is $($response.status), waiting..."
        }
    } catch {
        Write-Host "Waiting for server to respond... ($attempt / $maxAttempts)"
    }
    
    if (-not $isReady) {
        Start-Sleep -Seconds 5
        $attempt++
    }
}

if (-not $isReady) {
    Write-Host "SonarQube failed to start in time."
    exit 1
}

Write-Host "Running SonarScanner..."
# Wait a few more seconds just in case the API is up but login isn't fully ready
Start-Sleep -Seconds 10
sonar-scanner -Dsonar.host.url=http://localhost:9000 -Dsonar.login=admin -Dsonar.password=admin
