# Debug Instructions for Web UI

## Open Browser Console

**In Chrome/Edge:**
1. Press `F12` or `Ctrl+Shift+I`
2. Click the "Console" tab
3. Click the microphone button to start recording
4. Watch for console messages:
   - ✅ Connected to server
   - ✅ Pipeline started
   - 📊 Processing status
   - 📝 Transcription result received
   - ✅ Transcription item added to feed

## What to Look For

### If you see console logs but no transcripts:
- Check if `addTranscriptionItem` is being called
- Look for JavaScript errors in red

### If you don't see "Transcription result received":
- The WebSocket events aren't reaching frontend
- Check if browser is blocking WebSockets

### If recording stops automatically:
- Check terminal for error messages
- Look for "Error processing chunk" messages

## Quick Test

1. **Refresh browser** (Ctrl+F5)
2. **Open console** (F12)
3. **Click Start**
4. **Speak** "Hello, good morning"
5. **Check console** for:
   ```
   ✅ Pipeline started
   📊 Processing status: transcribing
   📝 Transcription result received: {chunk_id: 1, text: "...", ...}
   ✅ Transcription item added to feed
   ```

If you see all these messages, the transcripts should appear in the UI!

## Common Issues

**Issue**: "TypeError: Cannot read property 'map' of undefined"
**Fix**: Style markers might be undefined - FIXED in latest update

**Issue**: No console messages at all
**Fix**: Hard refresh browser (Ctrl+Shift+R)

**Issue**: WebSocket connection failed
**Fix**: Ensure Flask server is running on port 5000
