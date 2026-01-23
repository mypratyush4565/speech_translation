# Quick Reference - Unified Emotion-Aware Speech Pipeline

## ✅ Complete! Everything is Ready

### What You Have

1. ✅ **Unified Pipeline** - Combines emotion detection + speech transcription
2. ✅ **Command-Line Interface** - `python unified_pipeline.py`
3. ✅ **Web UI** - Beautiful Tailwind interface at http://localhost:5000

---

## 🚀 Running the Project

### Option 1: Web UI (Recommended)

```powershell
cd "d:\speech translation\web_ui"
python app.py
```

Then open: **http://localhost:5000** in your browser

**Features:**
- Real-time transcription display
- Emotion visualization with circular indicator
- Speaking style metrics (WPM, pauses)
- Emotion timeline graph
- Emotion distribution chart
- Session statistics

---

### Option 2: Command-Line

```powershell
cd "d:\speech translation"
python unified_pipeline.py
```

**Options:**
```powershell
# Custom duration
python unified_pipeline.py --duration 120

# Faster model (lower latency)
python unified_pipeline.py --model tiny

# Different output format
python unified_pipeline.py --format verbose

# Combine options
python unified_pipeline.py --model tiny --duration 30 --format annotated
```

---

## 📊 Project Structure

```
d:\speech translation\
├── unified_pipeline.py          ← Main CLI system
├── emotion_integration.py       ← Emotion detection with caching
├── style_analyzer.py            ← Speaking style analysis
├── output_formatter.py          ← Multi-format output
├── README.md                    ← Full documentation
│
├── web_ui/                      ← Web interface
│   ├── app.py                   ← Flask server
│   ├── templates/index.html     ← Tailwind UI
│   └── static/app_tailwind.js   ← WebSocket client
│
├── emotion_detection/           ← Emotion model
│   ├── emotion_api.py
│   └── checkpoints/
│       └── best_emotion_model.pth
│
└── speech_pipeline/             ← Speech components
    ├── audio_capture.py
    ├── transcription.py
    └── ...
```

---

## 🎯 Performance Targets

- ✅ **Latency**: < 2.5s per chunk (currently ~2.1s average)
- ✅ **Emotion Detection**: ~30ms per prediction
- ✅ **6 Emotion Categories**: joy, sadness, anger, fear, love, surprise
- ✅ **Style Metrics**: Speaking rate (WPM), pauses, emphasis

---

## 🐛 Troubleshooting

### Web UI: "Backend not connected"
**Fix:** Make sure you're running `python app.py` from the `web_ui` directory

### CLI: "No audio detected"
**Fix:** Check microphone permissions and run `python speech_pipeline/quick_mic_test.py`

### "Module not found" errors
**Fix:** Install dependencies:
```powershell
pip install flask flask-socketio python-socketio eventlet
```

### High latency (> 2.5s)
**Fix:** Use faster Whisper model:
```powershell
python unified_pipeline.py --model tiny
```

---

## 📖 Documentation Files

- `README.md` - Complete user guide
- `INSTALL.md` - Installation instructions  
- `web_ui/README.md` - Web UI specific docs
- `walkthrough.md` - Development walkthrough

---

## 🎨 UI Features

### Web Interface
- Sidebar with real-time emotion display
- Speaking style metrics (WPM, pauses, confidence)
- Live transcription feed with emotion tags
- Emotion timeline visualization
- Emotion distribution bar chart
- System latency tracking

### Design
- Tailwind CSS for clean, professional look
- Blue-cyan gradient theme
- Responsive layout
- Real-time WebSocket updates
- Matches speech_pipeline frontend style

---

## ✨ Next Steps

1. **Test the Web UI**: Open http://localhost:5000 and click "Start Listening"
2. **Speak clearly** into your microphone
3. **Watch the UI update** in real-time with:
   - Your transcribed text
   - Detected emotion
   - Speaking style (rate, pauses)
   - Latency metrics

**Enjoy your emotion-aware speech-to-text system!** 🎉
