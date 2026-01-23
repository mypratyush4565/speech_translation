# Installation Guide

## Quick Install

Run these commands in PowerShell:

```powershell
cd "d:\speech translation"

# Install all required dependencies
pip install torch transformers datasets
pip install sounddevice openai-whisper scipy numba
pip install langdetect sacremoses sentencepiece
pip install scikit-learn tqdm numpy
```

## Or use the requirements file:

```powershell
pip install -r unified_requirements.txt
```

## Verify Installation

```powershell
# Test emotion detection
python emotion_integration.py

# Test style analyzer
python style_analyzer.py

# Check if pipeline can start
python unified_pipeline.py --help
```

## Common Issues

### Missing sounddevice
```powershell
pip install sounddevice
```

### Missing whisper
```powershell
pip install openai-whisper
```

### Missing other dependencies
```powershell
pip install scipy numba langdetect sacremoses
```

## Run the Pipeline

### Option 1: Use the quick start script
```powershell
.\start_pipeline.ps1
```

### Option 2: Run directly
```powershell
# Basic - 60 seconds, annotated output
python unified_pipeline.py

# Custom duration and format
python unified_pipeline.py --duration 120 --format verbose

# Faster model for lower latency
python unified_pipeline.py --model tiny --duration 30
```

## Expected Output

After initialization, you should see:
```
🚀 Initializing Unified Emotion-Aware Pipeline...
✅ Audio capture initialized
✅ Transcriber initialized (base model)
✅ Language detector initialized
✅ Translator initialized
✅ Emotion integrator ready (lazy loading)
✅ Style analyzer ready
✅ Output formatter ready (annotated mode)
✅ Unified Pipeline initialized

Starting unified processing for 60 seconds...
```

Then speak into your microphone and see emotion-aware transcriptions!
