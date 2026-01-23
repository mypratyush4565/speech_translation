# main.py
import os
import time
import numpy as np
import tempfile
from pathlib import Path

# Set cache directory to system temp (works on any machine)
cache_dir = os.path.join(tempfile.gettempdir(), 'speech_pipeline_cache')
os.makedirs(cache_dir, exist_ok=True)
os.environ['XDG_CACHE_HOME'] = cache_dir
os.environ['HF_HOME'] = cache_dir

print(f"Cache directory: {cache_dir}")

from audio_capture import AudioCapture
from transcription import WhisperTranscriber
from language_detector import LanguageDetector
from translator import Translator
from dashboard import DashboardLogger

class SpeechPipeline:
    def __init__(self, target_language="en", log_file="session_log.json"):
        print("🚀 Initializing Speech Pipeline...")

        try:
            self.audio_capture = AudioCapture(sample_rate=16000, chunk_duration=3)
            print("✅ Audio capture initialized")
        except Exception as e:
            print(f"❌ Audio capture failed: {e}")
            raise

        try:
            self.transcriber = WhisperTranscriber(model_size="small", device="cpu")
            print("✅ Transcriber initialized")
        except Exception as e:
            print(f"❌ Transcriber failed: {e}")
            raise

        try:
            self.lang_detector = LanguageDetector()
            print("✅ Language detector initialized")
        except Exception as e:
            print(f"❌ Language detector failed: {e}")
            raise

        try:
            self.translator = Translator()
            print("✅ Translator initialized")
        except Exception as e:
            print(f"❌ Translator failed: {e}")
            raise

        self.logger = DashboardLogger(log_file=log_file)
        self.target_language = target_language

        self.metrics = {
            'chunks_processed': 0,
            'total_latency': 0,
            'transcription_latencies': [],
            'translation_latencies': [],
            'detection_latencies': [],
            'errors': 0
        }

        print("✅ Pipeline initialized\n")

    def process_audio_stream(self, duration_seconds=60):
        print(f"Starting real-time processing for {duration_seconds} seconds...")
        print(f"Target language: {self.target_language}\n")

        self.audio_capture.start_recording()
        start_time = time.time()
        chunk_count = 0
        empty_chunk_count = 0

        try:
            while time.time() - start_time < duration_seconds:
                # CRITICAL FIX: Clear stale chunks from queue before getting new one
                queue_size = self.audio_capture.audio_queue.qsize()
                if queue_size > 1:
                    print(f"⚠️  Clearing {queue_size - 1} stale chunks from queue")
                    # Remove all but the most recent chunk
                    for _ in range(queue_size - 1):
                        try:
                            self.audio_capture.audio_queue.get_nowait()
                        except:
                            break
                
                # Fetch audio chunk from queue
                audio_chunk = self.audio_capture.get_audio_chunk(timeout=1.0)

                if audio_chunk is None:
                    empty_chunk_count += 1
                    if empty_chunk_count >= 5:
                        print("⚠️ No audio detected for 5 chunks - check your microphone")
                        empty_chunk_count = 0
                    time.sleep(0.1)
                    continue

                empty_chunk_count = 0
                chunk_count += 1
                chunk_start = time.time()

                print(f"\n{'='*70}")
                print(f"🎯 Processing Chunk #{chunk_count}")
                print(f"{'='*70}")

                # DEBUG: Check audio quality
                max_amp = np.max(np.abs(audio_chunk))
                rms = np.sqrt(np.mean(audio_chunk**2))
                print(f"🔍 Audio stats: max_amp={max_amp:.6f}, rms={rms:.6f}")

                # 1️⃣ Transcription
                transcription_result = self.transcriber.transcribe(audio_chunk)
                transcribed_text = transcription_result['text']
                detected_lang = transcription_result['language']
                transcription_latency = transcription_result['latency']

                if not transcribed_text:
                    print("🔇 No speech detected")
                    self.logger.log_event("silent_chunk", {'chunk_number': chunk_count})
                    continue

                print(f"📝 Transcription: {transcribed_text}")
                print(f"🌍 Whisper detected language: {detected_lang}")
                print(f"⏱️ Transcription latency: {transcription_latency:.2f}s")

                self.logger.log_transcription(
                    transcribed_text, detected_lang, transcription_latency,
                    transcription_result.get('confidence', 0)
                )

                # 2️⃣ Language Detection
                detection_start = time.time()
                lang_info = self.lang_detector.detect_with_confidence(transcribed_text)
                precise_lang = lang_info['language']
                is_mixed = lang_info['is_mixed']
                detection_latency = time.time() - detection_start

                print(f"🔍 Precise detection: {precise_lang} (mixed: {is_mixed})")
                print(f"⏱️ Detection latency: {detection_latency:.2f}s")

                self.logger.log_language_detected(
                    transcribed_text, precise_lang, is_mixed, lang_info['confidence']
                )

                # 3️⃣ Translation
                translation_latency = 0
                if detected_lang != self.target_language:
                    translation_start = time.time()
                    translated_text = self.translator.translate_with_fallback(
                        transcribed_text, src_lang=detected_lang, tgt_lang=self.target_language
                    )
                    translation_latency = time.time() - translation_start

                    if translated_text:
                        print(f"🔄 Translation ({detected_lang}→{self.target_language}): {translated_text}")
                        print(f"⏱️ Translation latency: {translation_latency:.2f}s")
                        self.logger.log_translation(
                            transcribed_text, translated_text,
                            detected_lang, self.target_language, translation_latency
                        )
                    else:
                        print(f"❌ Translation not available for {detected_lang}→{self.target_language}")
                else:
                    print(f"✅ Already in target language ({self.target_language})")

                # 4️⃣ Metrics
                chunk_total_latency = time.time() - chunk_start
                self.metrics['chunks_processed'] += 1
                self.metrics['total_latency'] += chunk_total_latency
                self.metrics['transcription_latencies'].append(transcription_latency)
                self.metrics['translation_latencies'].append(translation_latency)
                self.metrics['detection_latencies'].append(detection_latency)

                print(f"⏱️ Total chunk latency: {chunk_total_latency:.2f}s")
                print(f"{'='*70}\n")
                
                # ADDED: Wait message for user
                print("🎤 Ready for next speech - speak when ready!\n")

        except KeyboardInterrupt:
            print("\n⚠️ Interrupted by user")
            self.logger.log_event("interrupted", {
                'chunks_processed': chunk_count,
                'duration_seconds': time.time() - start_time
            })

        except Exception as e:
            print(f"\n❌ Pipeline error: {e}")
            self.metrics['errors'] += 1
            self.logger.log_error("pipeline_error", str(e), {'chunk_number': chunk_count})

        finally:
            self.audio_capture.stop_recording()
            print(f"\n✅ Processed {chunk_count} audio chunks")
            self.print_summary()
            self.logger.save_logs()

    def print_summary(self):
        print(f"\n{'='*70}")
        print("📊 SESSION SUMMARY")
        print(f"{'='*70}")

        if self.metrics['chunks_processed'] == 0:
            print("No chunks processed")
            print(f"{'='*70}\n")
            return

        # Language detection summary
        lang_summary = self.lang_detector.get_summary()
        print(f"\n🌍 Language Detection:")
        print(f"  Total detections: {lang_summary.get('total_detections', 0)}")
        print(f"  Unique languages: {lang_summary.get('unique_languages', 0)}")
        if lang_summary.get('most_common'):
            print(f"  Most common:")
            for lang, count in lang_summary['most_common'][:3]:
                print(f"    - {lang}: {count} times")

        # Translation summary
        trans_summary = self.translator.get_summary()
        print(f"\n🔄 Translation:")
        print(f"  Total translations: {trans_summary.get('total_translations', 0)}")
        print(f"  Average latency: {trans_summary.get('average_latency', 0):.2f}s")
        if trans_summary.get('language_pairs'):
            print(f"  Language pairs:")
            for pair, count in trans_summary['language_pairs'].items():
                print(f"    - {pair}: {count} times")

        # Performance metrics
        print(f"\n⏱️ Performance Metrics:")
        print(f"  Total chunks processed: {self.metrics['chunks_processed']}")
        print(f"  Total pipeline latency: {self.metrics['total_latency']:.2f}s")

        if self.metrics['transcription_latencies']:
            print(f"  Average transcription latency: {np.mean(self.metrics['transcription_latencies']):.2f}s")

        if self.metrics['translation_latencies']:
            trans_latencies = [x for x in self.metrics['translation_latencies'] if x > 0]
            if trans_latencies:
                print(f"  Average translation latency: {np.mean(trans_latencies):.2f}s")

        if self.metrics['detection_latencies']:
            print(f"  Average detection latency: {np.mean(self.metrics['detection_latencies']):.2f}s")

        print(f"  Errors: {self.metrics['errors']}")

        # Last 5 detections
        history = self.lang_detector.get_history()
        if history:
            print(f"\n📜 Last 5 detections:")
            for i, entry in enumerate(history[-5:], 1):
                print(f"  {i}. {entry['language']}: {entry['text']}")

        print(f"{'='*70}\n")


# Run the pipeline
if __name__ == "__main__":
    pipeline = SpeechPipeline(target_language="en")
    try:
        pipeline.process_audio_stream(duration_seconds=60)
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()