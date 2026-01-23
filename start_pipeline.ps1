# Quick Start Script for Unified Pipeline
# Run this to start the emotion-aware speech-to-text system

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Unified Emotion-Aware Speech Pipeline" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if dependencies are installed
Write-Host "Checking dependencies..." -ForegroundColor Yellow

$dependencies = @("torch", "sounddevice", "whisper", "transformers")
$missing = @()

foreach ($dep in $dependencies) {
    $result = python -c "import $dep" 2>&1
    if ($LASTEXITCODE -ne 0) {
        $missing += $dep
    }
}

if ($missing.Count -gt 0) {
    Write-Host "Missing dependencies: $($missing -join ', ')" -ForegroundColor Red
    Write-Host "Installing missing dependencies..." -ForegroundColor Yellow
    
    if ($missing -contains "whisper") {
        pip install openai-whisper
    }
    pip install sounddevice scipy numba langdetect sacremoses
}

Write-Host "✓ All dependencies installed" -ForegroundColor Green
Write-Host ""

# Run the pipeline
Write-Host "Starting unified pipeline..." -ForegroundColor Green
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

python unified_pipeline.py --duration 60 --format annotated --model base
