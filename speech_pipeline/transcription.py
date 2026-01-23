import whisper
import time
import numpy as np

# Global model cache to avoid reloading
_WHISPER_CACHE = {}

# Common hallucination phrases Whisper generates
HALLUCINATION_PHRASES = [
    "thank you for watching",
    "thanks for watching", 
    "see you next time",
    "subscribe",
    "like and subscribe",
    "don't forget to",
    "click the bell",
    "i'll see you",
    "bye bye",
    "thank you so much",
    "thank you very much"
]

# Languages that are commonly hallucinated when audio is unclear
HALLUCINATION_LANGUAGES = ['ko', 'ja', 'zh', 'he', 'ar', 'th', 'vi']

class WhisperTranscriber:
    def __init__(self, model_size="base", device="cpu"):
        """
        model_size options: tiny, base, small, medium, large
        'base' is good balance of speed vs accuracy
        device: 'cpu' or 'cuda' (if GPU available)
        """
        self.model_size = model_size
        self.device = device
        self._load_model()
        
    def _load_model(self):
        """Load model from cache or load fresh"""
        cache_key = f"{self.model_size}_{self.device}"
        
        if cache_key not in _WHISPER_CACHE:
            print(f"📥 Loading Whisper {self.model_size} model on {self.device}...")
            try:
                self.model = whisper.load_model(self.model_size, device=self.device)
                _WHISPER_CACHE[cache_key] = self.model
                print("✅ Whisper model loaded")
            except Exception as e:
                print(f"❌ Failed to load Whisper model: {e}")
                raise
        else:
            print(f"✅ Using cached Whisper {self.model_size} model")
            self.model = _WHISPER_CACHE[cache_key]
    
    def is_hallucination(self, text, language, no_speech_prob):
        """Detect if text is a hallucination"""
        text_lower = text.lower().strip()
        
        # Check 1: Empty or very short
        if len(text.strip()) < 2:
            return True
        
        # Check 2: Common hallucination phrases
        for phrase in HALLUCINATION_PHRASES:
            if phrase in text_lower:
                print(f"🚫 Hallucination: Common phrase detected")
                return True
        
        # Check 3: Unexpected language with high no-speech probability
        # If no_speech > 0.5 but we got text in Korean/Japanese/etc, it's hallucination
        if no_speech_prob > 0.5 and language in HALLUCINATION_LANGUAGES:
            print(f"🚫 Hallucination: Unexpected language '{language}' with no_speech={no_speech_prob:.2f}")
            return True
        
        # Check 4: Repeated words
        words = text_lower.split()
        if len(words) > 5:
            word_counts = {}
            for word in words:
                if len(word) > 2:  # Only check words longer than 2 chars
                    word_counts[word] = word_counts.get(word, 0) + 1
            
            # If any word appears more than 5 times, likely hallucination
            if any(count > 5 for count in word_counts.values()):
                print(f"🚫 Hallucination: Repeated words detected")
                return True
        
        # Check 5: Single character or gibberish
        if len(text.strip()) == 1 and not text.isalnum():
            print(f"🚫 Hallucination: Single character")
            return True
        
        return False
    
    def preprocess_audio(self, audio_data):
        """Preprocess audio - simple and effective"""
        if audio_data is None or len(audio_data) == 0:
            return None
        
        # Ensure correct dtype
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        # Normalize to [-1, 1] range if needed
        max_val = np.max(np.abs(audio_data))
        if max_val > 1.0:
            audio_data = audio_data / (max_val + 1e-8)
        
        # Check if audio is too quiet (likely silence)
        rms = np.sqrt(np.mean(audio_data**2))
        max_amplitude = np.max(np.abs(audio_data))
        
        if max_amplitude < 0.001:
            print(f"⚠️  Audio too quiet (max: {max_amplitude:.6f}), likely silence")
            return None
        
        if rms < 0.003:
            print(f"⚠️  Very low RMS: {rms:.6f}, may be silence")
        
        return audio_data
        
    def transcribe(self, audio_data):
        """
        Transcribe audio chunk with aggressive hallucination detection
        
        Args:
            audio_data: numpy array of audio samples (float32, normalized to [-1, 1])
        
        Returns:
            dict with 'text', 'language', 'latency', and 'confidence'
        """
        if audio_data is None or len(audio_data) == 0:
            return {
                'text': '',
                'language': 'unknown',
                'latency': 0,
                'confidence': 0
            }
        
        start_time = time.time()
        
        try:
            # Preprocess audio
            audio_data = self.preprocess_audio(audio_data)
            
            if audio_data is None:
                return {
                    'text': '',
                    'language': 'unknown',
                    'latency': time.time() - start_time,
                    'confidence': 0
                }
            
            # Whisper transcription with anti-hallucination parameters
            result = self.model.transcribe(
                audio_data,
                task="transcribe",
                language=None,  # Auto-detect
                fp16=False,
                verbose=False,
                # Anti-hallucination parameters
                temperature=0.0,  # More deterministic
                compression_ratio_threshold=2.4,
                logprob_threshold=-1.0,
                no_speech_threshold=0.6,  # Higher threshold = more strict
                condition_on_previous_text=False,
                initial_prompt=None,
                word_timestamps=True,
            )
            
            latency = time.time() - start_time
            
            text = result['text'].strip()
            language = result.get('language', 'unknown')
            
            # Calculate confidence from segments
            confidence = 0.0
            no_speech_prob = 1.0
            
            if 'segments' in result and len(result['segments']) > 0:
                confidences = []
                no_speech_probs = []
                
                for seg in result['segments']:
                    if 'no_speech_prob' in seg:
                        no_speech_probs.append(seg['no_speech_prob'])
                    
                    if 'avg_logprob' in seg:
                        # Convert logprob to confidence
                        conf = np.exp(seg['avg_logprob'])
                        confidences.append(conf)
                
                if no_speech_probs:
                    no_speech_prob = np.mean(no_speech_probs)
                    confidence = 1.0 - no_speech_prob
                elif confidences:
                    confidence = np.mean(confidences)
                else:
                    confidence = 0.5
            
            # AGGRESSIVE HALLUCINATION DETECTION
            is_hallucination = self.is_hallucination(text, language, no_speech_prob)
            
            # Additional checks
            if not is_hallucination:
                # High no_speech_prob = probably silence, not speech
                if no_speech_prob > 0.7:
                    print(f"🚫 Discarding: Very high no-speech probability ({no_speech_prob:.2f})")
                    is_hallucination = True
                
                # Very low confidence
                elif confidence < 0.2:
                    print(f"🚫 Discarding: Very low confidence ({confidence:.2f})")
                    is_hallucination = True
            
            # If hallucination detected, return empty
            if is_hallucination:
                if text:
                    print(f"🚫 HALLUCINATION: '{text[:60]}'")
                return {
                    'text': '',
                    'language': 'unknown',
                    'latency': latency,
                    'confidence': 0,
                    'no_speech_prob': no_speech_prob
                }
            
            # Log good transcriptions
            if text:
                print(f"✅ Valid transcription: confidence={confidence:.2f}, no_speech={no_speech_prob:.2f}")
            
            return {
                'text': text,
                'language': language,
                'latency': latency,
                'confidence': confidence,
                'segments': result.get('segments', []),
                'no_speech_prob': no_speech_prob
            }
            
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            import traceback
            traceback.print_exc()
            return {
                'text': '',
                'language': 'unknown',
                'latency': time.time() - start_time,
                'confidence': 0,
                'error': str(e)
            }
    
    def clear_cache(self):
        """Clear the model cache (to free memory)"""
        global _WHISPER_CACHE
        _WHISPER_CACHE.clear()
        print("🗑️ Model cache cleared")