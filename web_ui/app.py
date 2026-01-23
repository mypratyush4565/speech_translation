"""
Flask Web UI Backend for Unified Emotion-Aware Speech Pipeline
FIXED: Proper WebSocket emission from background threads
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import sys
import os
from pathlib import Path
import threading
import queue
import json
import time

# Add parent directory to path
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

# Import pipeline components
from emotion_integration import EmotionIntegration
from style_analyzer import StyleAnalyzer
from output_formatter import OutputFormatter

# Import speech pipeline components
speech_pipeline_path = parent_dir / "speech_pipeline"
sys.path.insert(0, str(speech_pipeline_path))

from audio_capture import AudioCapture
from transcription import WhisperTranscriber

app = Flask(__name__)
app.config['SECRET_KEY'] = 'emotion-speech-pipeline-secret'

# IMPORTANT: async_mode='threading' for background thread emit support
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global pipeline state - RESET on every server start
pipeline_state = {
    'running': False,  # Always starts as False
    'audio_capture': None,
    'transcriber': None,
    'emotion_integrator': None,
    'style_analyzer': None,
    'formatter': None,
    'session_stats': {
        'chunks_processed': 0,
        'emotions_detected': {},
        'avg_latency': 0,
        'total_latency': 0
    }
}

processing_thread = None
stop_event = threading.Event()

# Ensure clean state on module load
stop_event.set()  # Stop any previous threads
print("🔄 Pipeline state reset")


def initialize_pipeline():
    """Initialize all pipeline components"""
    global pipeline_state
    
    if pipeline_state['audio_capture'] is None:
        pipeline_state['audio_capture'] = AudioCapture(sample_rate=16000, chunk_duration=3)
        print("✅ Audio capture initialized")
    
    if pipeline_state['transcriber'] is None:
        # Use 'tiny' model for lower latency (< 2.5s target)
        pipeline_state['transcriber'] = WhisperTranscriber(model_size="tiny", device="cpu")
        print("✅ Transcriber initialized (tiny model for low latency)")
    
    if pipeline_state['emotion_integrator'] is None:
        model_path = parent_dir / "emotion_detection" / "checkpoints" / "best_emotion_model.pth"
        pipeline_state['emotion_integrator'] = EmotionIntegration(model_path=str(model_path))
        print("✅ Emotion integrator initialized")
    
    if pipeline_state['style_analyzer'] is None:
        pipeline_state['style_analyzer'] = StyleAnalyzer()
        print("✅ Style analyzer initialized")
    
    if pipeline_state['formatter'] is None:
        pipeline_state['formatter'] = OutputFormatter(format_type='json')
        print("✅ Formatter initialized")


def emit_to_all(event, data):
    """Helper function to emit to all clients from background thread"""
    # Use namespace='/' explicitly for background thread emissions
    socketio.emit(event, data, namespace='/')
    print(f"📤 Emitted '{event}' to all clients")


def process_audio_stream():
    """Process audio stream and emit results via WebSocket"""
    global pipeline_state, stop_event
    
    audio_capture = pipeline_state['audio_capture']
    transcriber = pipeline_state['transcriber']
    emotion_integrator = pipeline_state['emotion_integrator']
    style_analyzer = pipeline_state['style_analyzer']
    
    audio_capture.start_recording()
    chunk_count = 0
    
    print("🎤 Recording started...")
    print("🎙️ Audio stream LIVE - speak now!")
    
    try:
        while not stop_event.is_set():
            # Get audio chunk
            audio_chunk = audio_capture.get_audio_chunk(timeout=1.0)
            
            if audio_chunk is None:
                continue
            
            chunk_count += 1
            chunk_start = time.time()
            
            try:
                # Emit processing status - USE emit_to_all for background thread!
                emit_to_all('processing_status', {'status': 'transcribing', 'chunk': chunk_count})
                
                # Transcription
                transcription_result = transcriber.transcribe(audio_chunk)
                transcribed_text = transcription_result['text']
                
                if not transcribed_text:
                    emit_to_all('processing_status', {'status': 'no_speech', 'chunk': chunk_count})
                    continue
                
                # Emotion detection
                emit_to_all('processing_status', {'status': 'detecting_emotion', 'chunk': chunk_count})
                try:
                   emotion_result = emotion_integrator.predict(transcribed_text)
                except Exception as e:
                    print(f"⚠️ Emotion detection error: {e}")
                    emotion_result = {
                        'emotion': 'neutral',
                        'intensity': 0.0,
                        'confidence': 0.0
                    }
                
                # Style analysis
                try:
                    style_result = style_analyzer.analyze(transcription_result)
                except Exception as e:
                    print(f"⚠️ Style analysis error: {e}")
                    style_result = {
                        'speaking_rate': 0.0,
                        'speaking_rate_label': 'unknown',
                        'num_pauses': 0,
                        'style_markers': []
                    }
                
                # Calculate latency
                chunk_latency = time.time() - chunk_start
                
                # Update session stats
                pipeline_state['session_stats']['chunks_processed'] += 1
                pipeline_state['session_stats']['total_latency'] += chunk_latency
                pipeline_state['session_stats']['avg_latency'] = (
                    pipeline_state['session_stats']['total_latency'] / 
                    pipeline_state['session_stats']['chunks_processed']
                )
                
                # Update emotion counts
                emotion_label = emotion_result['emotion']
                if emotion_label not in pipeline_state['session_stats']['emotions_detected']:
                    pipeline_state['session_stats']['emotions_detected'][emotion_label] = 0
                pipeline_state['session_stats']['emotions_detected'][emotion_label] += 1
                
                # Prepare result
                result = {
                    'chunk_id': chunk_count,
                    'text': transcribed_text,
                    'language': transcription_result['language'],
                    'emotion': {
                        'label': emotion_result['emotion'],
                        'intensity': emotion_result['intensity'],
                        'confidence': emotion_result['confidence']
                    },
                    'style': {
                        'speaking_rate': style_result['speaking_rate'],
                        'speaking_rate_label': style_result['speaking_rate_label'],
                        'num_pauses': style_result['num_pauses'],
                        'markers': style_result['style_markers']
                    },
                    'latency': chunk_latency,
                    'timestamp': time.time()
                }
                
                # EMIT TO ALL CLIENTS - This is the key fix!
                print(f"📤 Sending transcription to frontend: '{transcribed_text}'")
                emit_to_all('transcription_result', result)
                
                # Emit updated stats
                emit_to_all('session_stats', pipeline_state['session_stats'])
                
                print(f"✅ Chunk #{chunk_count}: '{transcribed_text}' ({emotion_result['emotion']})")
                
            except Exception as chunk_error:
                print(f"⚠️ Error processing chunk #{chunk_count}: {chunk_error}")
                emit_to_all('error', {'message': f'Chunk error: {str(chunk_error)}'})
                continue
    
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        audio_capture.stop_recording()
        pipeline_state['running'] = False
        emit_to_all('pipeline_stopped', {'chunks_processed': chunk_count})
        print(f"✅ Stopped. Processed {chunk_count} chunks.")


@app.route('/')
def index():
    """Serve the main UI"""
    return render_template('index.html')


@app.route('/api/status')
def get_status():
    """Get pipeline status"""
    return jsonify({
        'running': pipeline_state['running'],
        'stats': pipeline_state['session_stats']
    })


@socketio.on('start_pipeline')
def handle_start_pipeline(data):
    """Start the speech pipeline"""
    global processing_thread, stop_event, pipeline_state
    
    print("📥 Received start_pipeline request")
    
    if pipeline_state['running']:
        emit('error', {'message': 'Pipeline already running'})
        return
    
    try:
        # Initialize if needed
        initialize_pipeline()
        
        # Reset stats
        pipeline_state['session_stats'] = {
            'chunks_processed': 0,
            'emotions_detected': {},
            'avg_latency': 0,
            'total_latency': 0
        }
        
        # Start processing
        pipeline_state['running'] = True
        stop_event.clear()
        
        # Use socketio.start_background_task for proper thread handling
        processing_thread = socketio.start_background_task(process_audio_stream)
        
        print("📤 Emitting pipeline_started event")
        emit('pipeline_started', {'message': 'Pipeline started successfully'})
        
    except Exception as e:
        print(f"❌ Error starting pipeline: {e}")
        emit('error', {'message': f'Failed to start pipeline: {str(e)}'})


@socketio.on('stop_pipeline')
def handle_stop_pipeline():
    """Stop the speech pipeline"""
    global stop_event, pipeline_state
    
    print("📥 Received stop_pipeline request")
    
    if not pipeline_state['running']:
        emit('error', {'message': 'Pipeline not running'})
        return
    
    stop_event.set()
    pipeline_state['running'] = False
    
    print("📤 Emitting pipeline_stopped event")
    emit('pipeline_stopped', {'message': 'Pipeline stopped'})


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('✅ Client connected')
    emit('connected', {'message': 'Connected to server'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('❌ Client disconnected')


if __name__ == '__main__':
    print("🚀 Starting Emotion-Aware Speech Pipeline Web UI...")
    print("📱 Open http://localhost:5000 in your browser")
    print("⚠️  Make sure to refresh browser after starting!")
    socketio.run(app, debug=False, host='0.0.0.0', port=5000)
