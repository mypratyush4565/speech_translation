# Unified Emotion-Aware Speech-to-Text Pipeline

A real-time speech-to-text system that preserves emotions and speaking style with edge latency < 2.5 seconds.

## Features

✅ **Real-time Speech Transcription** - Using OpenAI Whisper  
✅ **Emotion Detection** - 6 emotions (joy, sadness, anger, fear, love, surprise)  
✅ **Speaking Style Analysis** - Speaking rate, pauses, emphasis detection  
✅ **Multi-format Output** - Plain, annotated, JSON, verbose modes  
✅ **Language Detection** - Auto-detect speech language  
✅ **Translation Support** - Translate to target language  
✅ **Low Latency** - Optimized for < 2.5s processing time

## Quick Start

### 1. Installation

```bash
cd "d:\speech translation"

# Install dependencies
pip install -r unified_requirements.txt
```

### 2. Run the Unified Pipeline

```bash
# Basic usage (60 seconds, annotated output)
python unified_pipeline.py

# Custom duration and format
python unified_pipeline.py --duration 120 --format verbose

# Faster model for lower latency
python unified_pipeline.py --model tiny --format annotated
```

### 3. Command Line Options

```
--duration SECONDS    Processing duration (default: 60)
--format FORMAT       Output format: plain, annotated, json, verbose (default: annotated)
--model MODEL         Whisper model: tiny, base, small (default: base)
--target-lang LANG    Target translation language (default: en)
```

## Output Examples

### Annotated Format (Default)
```
[JOY:0.87] I'm so excited about this project! [FAST]
✅ Latency: 2.1s

[SADNESS:0.72] I feel a bit down today. [SLOW] [PAUSE]
✅ Latency: 2.3s
```

### Verbose Format
```
📝 Text: I'm so excited about this project!
🌍 Language: en
😊 Emotion: joy (intensity: 0.87, confidence: 94.2%)
🗣️ Style: 190 WPM (fast), 1 pause(s)
✅ Latency: 2.1s
```

### JSON Format
```json
{
  "text": "I'm so excited about this project!",
  "language": "en",
  "emotion": {
    "label": "joy",
    "intensity": 0.87,
    "confidence": 0.942
  },
  "style": {
    "speaking_rate": 190.0,
    "speaking_rate_label": "fast",
    "num_pauses": 1,
    "markers": ["FAST", "PAUSE"]
  }
}
```

## Architecture

```
Audio Capture (3s chunks, 16kHz)
    ↓
Whisper Transcription
    ├→ Text + Language + Word Timestamps
    ↓
Emotion Detection (parallel processing)
    ├→ Emotion + Intensity + Confidence
    ↓
Style Analysis (from word timestamps)
    ├→ Speaking Rate + Pauses + Emphasis
    ↓
Output Formatter
    ├→ Plain / Annotated / JSON / Verbose
```

## Project Structure

```
d:\speech translation\
├── unified_pipeline.py          # Main unified pipeline
├── emotion_integration.py       # Emotion detection wrapper
├── style_analyzer.py            # Speaking style analyzer
├── output_formatter.py          # Multi-format output
├── unified_requirements.txt     # Dependencies
│
├── emotion_detection/           # Emotion detection model
│   ├── emotion_api.py          # EmotionDetector API
│   └── checkpoints/
│       └── best_emotion_model.pth
│
├── speech_pipeline/             # Speech processing components
│   ├── audio_capture.py        # Microphone capture
│   ├── transcription.py        # Whisper transcriber
│   ├── language_detector.py    # Language detection
│   ├── translator.py           # Translation
│   └── dashboard.py            # Logging
│
└── tests/
    ├── test_emotion_integration.py
    └── test_style_analyzer.py
```

## Running Tests

```bash
# Test emotion integration
python test_emotion_integration.py

# Test style analyzer
python test_style_analyzer.py

# Test individual components
cd emotion_detection
python emotion_api.py

cd speech_pipeline
python quick_mic_test.py
```

## Performance Metrics

**Target Latency**: < 2.5 seconds per 3-second chunk

**Breakdown** (typical):
- Audio capture: ~0s (streaming)
- Transcription (base model): 1.2-1.8s
- Emotion detection: 0.02-0.05s
- Style analysis: 0.01-0.02s
- Translation (if needed): 0.3-0.8s
- **Total**: ~2.0-2.5s ✅

## Emotion Labels

The system detects 6 emotions:
- **joy** - Happiness, excitement, positive feelings
- **sadness** - Sadness, disappointment, grief
- **anger** - Anger, frustration, annoyance
- **fear** - Fear, anxiety, worry
- **love** - Love, affection, care
- **surprise** - Surprise, shock, amazement

## Speaking Style Markers

- **FAST** - Speaking rate > 180 WPM
- **SLOW** - Speaking rate < 100 WPM
- **PAUSE** - Detected pauses > 0.5s between words

## Troubleshooting

### No audio detected
```bash
# Check microphone
cd speech_pipeline
python quick_mic_test.py
```

### High latency (> 2.5s)
- Use `--model tiny` for faster transcription
- Check CPU usage
- Ensure no other audio apps are running

### Emotion model not found
```bash
# Verify model exists
python -c "import os; print(os.path.exists('emotion_detection/checkpoints/best_emotion_model.pth'))"
```

### Import errors
```bash
# Reinstall dependencies
pip install -r unified_requirements.txt --upgrade
```

## Advanced Usage

### Custom Emotion Thresholds
Edit `emotion_integration.py` to adjust intensity/confidence thresholds.

### Custom Style Thresholds
Edit `style_analyzer.py` to change WPM thresholds or pause detection.

### Batch Processing
```python
from emotion_integration import EmotionIntegration

integrator = EmotionIntegration()
texts = ["Happy text", "Sad text", "Angry text"]
results = integrator.predict_batch(texts)
```

## System Requirements

- **Python**: 3.8+
- **RAM**: 4GB minimum, 8GB recommended
- **Microphone**: Any USB or built-in microphone
- **OS**: Windows, Linux, macOS

## Credits

- **Whisper**: OpenAI Whisper for transcription
- **Emotion Model**: Custom LSTM trained on emotion dataset
- **Translation**: MarianMT models from HuggingFace

## License

MIT License - See individual component licenses for details.
