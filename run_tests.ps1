# Launch script for test.py and test_stdio.py (PowerShell)
# Usage: .\run_tests.ps1 [test|test_stdio]

param(
    [string]$TestFile = "test.py"
)

Write-Host "🚀 Launching MCP Fundamentals Test Suite" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Test file: $TestFile" -ForegroundColor Cyan
Write-Host ""

# Navigate to project directory
Set-Location $PSScriptRoot

# Check if virtual environment exists
if (-not (Test-Path ".venv")) {
    Write-Host "⚠️  Virtual environment not found. Creating..." -ForegroundColor Yellow
    python -m venv .venv
}

# Activate virtual environment
Write-Host "📦 Activating virtual environment..." -ForegroundColor Cyan
& .\.venv\Scripts\Activate.ps1

# Install/upgrade dependencies
Write-Host "📥 Installing dependencies..." -ForegroundColor Cyan
python -m pip install --upgrade pip

# Install agent dependencies
if (Test-Path "agent\requirements.txt") {
    Write-Host "   Installing agent dependencies..." -ForegroundColor Cyan
    pip install -r agent\requirements.txt
}

# Install MCP server dependencies
if (Test-Path "mcp_server\requirements.txt") {
    Write-Host "   Installing MCP server dependencies..." -ForegroundColor Cyan
    pip install -r mcp_server\requirements.txt
}

# Check if DIAL_API_KEY is set
if (-not $env:DIAL_API_KEY) {
    Write-Host "⚠️  DIAL_API_KEY not set. Using default from test file" -ForegroundColor Yellow
    Write-Host "   To set: `$env:DIAL_API_KEY='your-key-here'" -ForegroundColor Yellow
} else {
    Write-Host "✅ DIAL_API_KEY is set" -ForegroundColor Green
}

# Check Docker services
Write-Host "🐳 Checking Docker services..." -ForegroundColor Cyan
$dockerStatus = docker compose ps 2>&1
if ($dockerStatus -match "Up") {
    Write-Host "✅ Docker services are running" -ForegroundColor Green
} else {
    Write-Host "⚠️  Docker services may not be running" -ForegroundColor Yellow
    Write-Host "   Starting Docker services..." -ForegroundColor Yellow
    docker compose up -d
    Write-Host "   Waiting 10 seconds for services to initialize..." -ForegroundColor Yellow
    Start-Sleep -Seconds 10
}

# Check User Service health
if ($TestFile -eq "test.py") {
    Write-Host "🏥 Checking User Service health..." -ForegroundColor Cyan
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8041/health" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ User Service is healthy" -ForegroundColor Green
        }
    } catch {
        Write-Host "⚠️  User Service may not be ready yet" -ForegroundColor Yellow
        Write-Host "   Waiting additional 10 seconds..." -ForegroundColor Yellow
        Start-Sleep -Seconds 10
    }
    
    # Check if MCP server is running
    Write-Host "🔍 Checking MCP server..." -ForegroundColor Cyan
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8005/health" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ MCP server is running" -ForegroundColor Green
        }
    } catch {
        Write-Host "⚠️  MCP server is not running on port 8005" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "   To start MCP server:" -ForegroundColor Yellow
        Write-Host "   1. Activate virtual environment: .\.venv\Scripts\Activate.ps1" -ForegroundColor Yellow
        Write-Host "   2. Run: python mcp_server\server.py" -ForegroundColor Yellow
        Write-Host "   3. Keep it running in a separate terminal" -ForegroundColor Yellow
        Write-Host ""
        $continue = Read-Host "   Continue anyway? (y/n)"
        if ($continue -ne "y" -and $continue -ne "Y") {
            Write-Host "❌ Exiting. Please start MCP server first." -ForegroundColor Red
            exit 1
        }
    }
}

# For test_stdio.py, check Docker is available
if ($TestFile -eq "test_stdio.py") {
    Write-Host "🐳 Checking Docker availability..." -ForegroundColor Cyan
    try {
        docker ps | Out-Null
        Write-Host "✅ Docker is available" -ForegroundColor Green
    } catch {
        Write-Host "❌ Docker is not available or not running" -ForegroundColor Red
        exit 1
    }
}

# Run tests
Write-Host ""
Write-Host "🧪 Running test suite: $TestFile" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
python $TestFile

Write-Host ""
Write-Host "✅ Test suite completed!" -ForegroundColor Green

