# Web UI for Emotion-Aware Speech Pipeline

Beautiful web interface for the unified emotion-aware speech-to-text pipeline.

## Features

✨ **Real-time Transcription** - Live speech-to-text with WebSocket updates  
😊 **Emotion Visualization** - Animated emotion display with confidence meter  
🎤 **Style Metrics** - Speaking rate, pauses, and style markers  
📊 **Session Statistics** - Live processing metrics and latency tracking  
📈 **Emotion Distribution** - Visual breakdown of detected emotions  

## Quick Start

### 1. Install Dependencies

```bash
cd "d:\speech translation\web_ui"
pip install -r requirements.txt
```

### 2. Run the Server

```bash
python app.py
```

### 3. Open Browser

Navigate to: **http://localhost:5000**

## Screenshots

The UI includes:
- **Control Panel** - Start/Stop buttons with gradient styling
- **Live Transcription Feed** - Scrolling list of transcribed text with emotion tags
- **Current Emotion Display** - Large animated emotion icon with confidence bar
- **Speaking Style Metrics** - WPM rate and pause detection
- **Session Stats** - Chunks processed and average latency
- **Emotion Distribution** - Bar chart showing emotion breakdown

## Design

- **Modern & Vibrant** - Gradient backgrounds and colorful emotion indicators
- **Smooth Animations** - Transitions and micro-interactions
- **Clean Typography** - Inter font for excellent readability
- **Responsive** - Works on desktop and mobile
- **Real-time Updates** - WebSocket-powered live data

## Architecture

```
Frontend (HTML/CSS/JS)
    ↓ WebSocket
Backend (Flask + SocketIO)
    ↓
Unified Pipeline
    ├─ Audio Capture
    ├─ Whisper Transcription
    ├─ Emotion Detection
    └─ Style Analysis
```

## Customization

### Change Colors

Edit `static/style.css` and modify the `:root` variables:

```css
:root {
    --primary: #6366f1;
    --secondary: #8b5cf6;
    /* ... more colors */
}
```

### Adjust Layout

modify the grid layout in `.metrics-grid` or other sections.

### Add Features

Extend `app.py` to add custom processing or endpoints.

## API Endpoints

- `GET /` - Main UI page
- `GET /api/status` - Pipeline status JSON
- WebSocket `start_pipeline` - Start processing
- WebSocket `stop_pipeline` - Stop processing  
- WebSocket `transcription_result` - Receives results
- WebSocket `session_stats` - Receives stats updates

## Troubleshooting

**Port already in use:**
```bash
# Change port in app.py
socketio.run(app, port=5001)
```

**WebSocket connection fails:**
- Check firewall settings
- Try http://127.0.0.1:5000 instead of localhost

**No audio detected:**
- Ensure microphone permissions granted
- Check microphone is working in system settings
