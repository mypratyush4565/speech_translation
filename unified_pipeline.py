"""
Unified Emotion-Aware Speech-to-Text Pipeline
Combines speech transcription, emotion detection, and style analysis
Target: < 2.5s latency per chunk
"""

import os
import time
import numpy as np
import tempfile
import sys
from pathlib import Path

# Set cache directory to system temp
cache_dir = os.path.join(tempfile.gettempdir(), 'unified_pipeline_cache')
os.makedirs(cache_dir, exist_ok=True)
os.environ['XDG_CACHE_HOME'] = cache_dir
os.environ['HF_HOME'] = cache_dir

print(f"Cache directory: {cache_dir}")

# Add speech_pipeline to path
speech_pipeline_path = Path(__file__).parent / "speech_pipeline"
if str(speech_pipeline_path) not in sys.path:
    sys.path.insert(0, str(speech_pipeline_path))

from audio_capture import AudioCapture
from transcription import WhisperTranscriber
from language_detector import LanguageDetector
from translator import Translator
from dashboard import DashboardLogger

# Import unified components
from emotion_integration import EmotionIntegration
from style_analyzer import StyleAnalyzer
from output_formatter import OutputFormatter


class UnifiedPipeline:
    """
    Unified speech-to-text pipeline with emotion and style awareness
    """
    
    def __init__(self, 
                 target_language="en",
                 output_format="annotated",
                 log_file="unified_session_log.json",
                 whisper_model="base"):
        """
        Args:
            target_language: Target language for translation
            output_format: 'plain', 'annotated', 'json', 'verbose'
            log_file: Session log file path
            whisper_model: Whisper model size (tiny, base, small)
        """
        print("🚀 Initializing Unified Emotion-Aware Pipeline...")
        
        # Audio capture
        try:
            self.audio_capture = AudioCapture(sample_rate=16000, chunk_duration=3)
            print("✅ Audio capture initialized")
        except Exception as e:
            print(f"❌ Audio capture failed: {e}")
            raise
        
        # Transcriber (using base model for speed)
        try:
            self.transcriber = WhisperTranscriber(model_size=whisper_model, device="cpu")
            print(f"✅ Transcriber initialized ({whisper_model} model)")
        except Exception as e:
            print(f"❌ Transcriber failed: {e}")
            raise
        
        # Language detector
        try:
            self.lang_detector = LanguageDetector()
            print("✅ Language detector initialized")
        except Exception as e:
            print(f"❌ Language detector failed: {e}")
            raise
        
        # Translator
        try:
            self.translator = Translator()
            print("✅ Translator initialized")
        except Exception as e:
            print(f"❌ Translator failed: {e}")
            raise
        
        # Emotion integration (lazy loaded)
        self.emotion_integrator = EmotionIntegration()
        print("✅ Emotion integrator ready (lazy loading)")
        
        # Style analyzer
        self.style_analyzer = StyleAnalyzer()
        print("✅ Style analyzer ready")
        
        # Output formatter
        self.formatter = OutputFormatter(format_type=output_format)
        print(f"✅ Output formatter ready ({output_format} mode)")
        
        # Logger
        self.logger = DashboardLogger(log_file=log_file)
        self.target_language = target_language
        
        # Metrics
        self.metrics = {
            'chunks_processed': 0,
            'total_latency': 0,
            'transcription_latencies': [],
            'emotion_latencies': [],
            'style_latencies': [],
            'translation_latencies': [],
            'emotions_detected': {},
            'errors': 0
        }
        
        print("✅ Unified Pipeline initialized\\n")
    
    def process_audio_stream(self, duration_seconds=60):
        """
        Process audio stream in real-time with emotion and style detection
        
        Args:
            duration_seconds: How long to run (seconds)
        """
        print(f"Starting unified processing for {duration_seconds} seconds...")
        print(f"Target language: {self.target_language}")
        print(f"Output format: {self.formatter.format_type}\\n")
        
        self.audio_capture.start_recording()
        start_time = time.time()
        chunk_count = 0
        empty_chunk_count = 0
        
        try:
            while time.time() - start_time < duration_seconds:
                # Get audio chunk
                audio_chunk = self.audio_capture.get_audio_chunk(timeout=1.0)
                
                if audio_chunk is None:
                    empty_chunk_count += 1
                    if empty_chunk_count >= 5:
                        print("⚠️ No audio detected - speak into microphone")
                        empty_chunk_count = 0
                    time.sleep(0.1)
                    continue
                
                empty_chunk_count = 0
                chunk_count += 1
                chunk_start = time.time()
                
                print(f"\\n{'='*70}")
                print(f"🎯 Processing Chunk #{chunk_count}")
                print(f"{'='*70}")
                
                # 1️⃣ TRANSCRIPTION
                transcription_result = self.transcriber.transcribe(audio_chunk)
                transcribed_text = transcription_result['text']
                detected_lang = transcription_result['language']
                transcription_latency = transcription_result['latency']
                
                if not transcribed_text:
                    print("🔇 No speech detected")
                    continue
                
                print(f"📝 Transcription: {transcribed_text}")
                print(f"🌍 Language: {detected_lang}")
                print(f"⏱️ Transcription: {transcription_latency:.3f}s")
                
                # 2️⃣ EMOTION DETECTION (parallel with other processing)
                emotion_start = time.time()
                emotion_result = self.emotion_integrator.predict(transcribed_text)
                emotion_latency = time.time() - emotion_start
                
                print(f"😊 Emotion: {emotion_result['emotion']} "
                      f"(intensity: {emotion_result['intensity']:.2f}, "
                      f"confidence: {emotion_result['confidence']:.1%})")
                print(f"⏱️ Emotion: {emotion_latency:.3f}s")
                
                # Update emotion counts
                emotion_label = emotion_result['emotion']
                self.metrics['emotions_detected'][emotion_label] = \
                    self.metrics['emotions_detected'].get(emotion_label, 0) + 1
                
                # 3️⃣ STYLE ANALYSIS
                style_start = time.time()
                style_result = self.style_analyzer.analyze(transcription_result)
                style_latency = time.time() - style_start
                
                if style_result['style_markers']:
                    print(f"🗣️ Style: {self.style_analyzer.format_summary(style_result)}")
                    print(f"⏱️ Style: {style_latency:.3f}s")
                
                # 4️⃣ TRANSLATION (if needed)
                translated_text = None
                translation_latency = 0
                
                if detected_lang != self.target_language:
                    translation_start = time.time()
                    translated_text = self.translator.translate_with_fallback(
                        transcribed_text, 
                        src_lang=detected_lang, 
                        tgt_lang=self.target_language
                    )
                    translation_latency = time.time() - translation_start
                    
                    if translated_text:
                        print(f"🔄 Translation: {translated_text}")
                        print(f"⏱️ Translation: {translation_latency:.3f}s")
                
                # 5️⃣ FORMAT OUTPUT
                formatted_output = self.formatter.format(
                    transcribed_text,
                    emotion_result,
                    style_result,
                    detected_lang,
                    translated_text
                )
                
                # Calculate total latency
                chunk_total_latency = time.time() - chunk_start
                
                # Display formatted output
                print(f"\\n{'─'*70}")
                print("📊 UNIFIED OUTPUT:")
                print(f"{'─'*70}")
                print(formatted_output)
                print(f"{'─'*70}")
                
                # Latency check
                latency_indicator = "✅" if chunk_total_latency < 2.5 else "⚠️"
                print(f"{latency_indicator} Total latency: {chunk_total_latency:.3f}s")
                print(f"{'='*70}\\n")
                
                # Update metrics
                self.metrics['chunks_processed'] += 1
                self.metrics['total_latency'] += chunk_total_latency
                self.metrics['transcription_latencies'].append(transcription_latency)
                self.metrics['emotion_latencies'].append(emotion_latency)
                self.metrics['style_latencies'].append(style_latency)
                self.metrics['translation_latencies'].append(translation_latency)
                
                # Log to dashboard
                self.logger.log_transcription(
                    transcribed_text, detected_lang, transcription_latency,
                    transcription_result.get('confidence', 0)
                )
                
                print("🎤 Ready for next speech - speak when ready!\\n")
        
        except KeyboardInterrupt:
            print("\\n⚠️ Interrupted by user")
        
        except Exception as e:
            print(f"\\n❌ Pipeline error: {e}")
            self.metrics['errors'] += 1
            import traceback
            traceback.print_exc()
        
        finally:
            self.audio_capture.stop_recording()
            print(f"\\n✅ Processed {chunk_count} audio chunks")
            self.print_summary()
            self.logger.save_logs()
    
    def print_summary(self):
        """Print session summary with emotion and style statistics"""
        print(f"\\n{'='*70}")
        print("📊 SESSION SUMMARY")
        print(f"{'='*70}")
        
        if self.metrics['chunks_processed'] == 0:
            print("No chunks processed")
            print(f"{'='*70}\\n")
            return
        
        # Performance metrics
        print(f"\\n⏱️ Performance:")
        print(f"  Total chunks: {self.metrics['chunks_processed']}")
        print(f"  Total latency: {self.metrics['total_latency']:.2f}s")
        
        if self.metrics['transcription_latencies']:
            avg_trans = np.mean(self.metrics['transcription_latencies'])
            print(f"  Avg transcription: {avg_trans:.3f}s")
        
        if self.metrics['emotion_latencies']:
            avg_emotion = np.mean(self.metrics['emotion_latencies'])
            print(f"  Avg emotion: {avg_emotion:.3f}s")
        
        if self.metrics['style_latencies']:
            avg_style = np.mean(self.metrics['style_latencies'])
            print(f"  Avg style: {avg_style:.3f}s")
        
        trans_latencies = [x for x in self.metrics['translation_latencies'] if x > 0]
        if trans_latencies:
            avg_trans_lat = np.mean(trans_latencies)
            print(f"  Avg translation: {avg_trans_lat:.3f}s")
        
        avg_total = self.metrics['total_latency'] / self.metrics['chunks_processed']
        latency_status = "✅" if avg_total < 2.5 else "⚠️"
        print(f"  {latency_status} Avg total: {avg_total:.3f}s (target: <2.5s)")
        
        # Emotion statistics
        print(f"\\n😊 Emotions Detected:")
        if self.metrics['emotions_detected']:
            for emotion, count in sorted(
                self.metrics['emotions_detected'].items(),
                key=lambda x: x[1],
                reverse=True
            ):
                print(f"  - {emotion}: {count}")
        else:
            print("  No emotions detected")
        
        # Emotion integrator stats
        emotion_stats = self.emotion_integrator.get_stats()
        print(f"\\n📊 Emotion Model Stats:")
        print(f"  Total predictions: {emotion_stats['total_predictions']}")
        print(f"  Cache hits: {emotion_stats['cache_hits']}")
        print(f"  Cache hit rate: {emotion_stats['cache_hit_rate']:.1%}")
        print(f"  Average latency: {emotion_stats['average_latency']:.3f}s")
        
        print(f"  Errors: {self.metrics['errors']}")
        print(f"{'='*70}\\n")


# Main entry point
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Unified Emotion-Aware Speech Pipeline')
    parser.add_argument('--duration', type=int, default=60,
                       help='Processing duration in seconds (default: 60)')
    parser.add_argument('--format', type=str, default='annotated',
                       choices=['plain', 'annotated', 'json', 'verbose'],
                       help='Output format (default: annotated)')
    parser.add_argument('--model', type=str, default='base',
                       choices=['tiny', 'base', 'small'],
                       help='Whisper model size (default: base)')
    parser.add_argument('--target-lang', type=str, default='en',
                       help='Target language for translation (default: en)')
    
    args = parser.parse_args()
    
    try:
        pipeline = UnifiedPipeline(
            target_language=args.target_lang,
            output_format=args.format,
            whisper_model=args.model
        )
        pipeline.process_audio_stream(duration_seconds=args.duration)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
