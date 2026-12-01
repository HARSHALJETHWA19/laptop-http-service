$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host 'Docker is missing. Install Docker Desktop, open it, then run this command again.'
    Write-Host 'https://docs.docker.com/desktop/setup/install/windows-install/'
    exit 1
}

docker compose version --short
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Docker Compose is missing. Update Docker Desktop, then try again.'
    exit 1
}

docker info --format '{{.ServerVersion}}'
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Docker is installed but its engine is unavailable. Open Docker Desktop and wait for the engine to start.'
    exit 1
}

docker compose up -d --build --wait --wait-timeout 60 web
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "`nService: http://127.0.0.1:8080/hello"
Write-Host 'Health:  http://127.0.0.1:8080/healthz'
