from langdetect import detect, detect_langs, DetectorFactory, LangDetectException
import re
from collections import Counter

# Ensure consistent results
DetectorFactory.seed = 0

class LanguageDetector:
    def __init__(self):
        self.language_history = []
        
        # Unicode ranges for different scripts
        self.unicode_ranges = {
            'hi': (0x0900, 0x097F),  # Devanagari (Hindi)
            'ta': (0x0B80, 0x0BFF),  # Tamil
            'te': (0x0C00, 0x0C7F),  # Telugu
            'ml': (0x0D00, 0x0D7F),  # Malayalam
            'kn': (0x0C80, 0x0CFF),  # Kannada
            'gu': (0x0A80, 0x0AFF),  # Gujarati
            'bn': (0x0980, 0x09FF),  # Bengali
        }
        
    def detect_language(self, text):
        """
        Detect language with code-mixing support
        
        Returns:
            str: Language code (e.g., 'en', 'hi', 'hi_mixed', 'unknown')
        """
        if not text or len(text.strip()) < 3:
            return "unknown"
        
        try:
            text = text.strip()
            
            # FIX: Use sentence-level detection instead of word-level
            detected_lang = detect(text)
            
            # Get confidence scores
            try:
                lang_probs = detect_langs(text)
                primary_prob = lang_probs[0].prob if lang_probs else 0
            except:
                primary_prob = 1.0
            
            # Check for code-mixing by analyzing script distribution
            is_mixed = self._is_code_mixed(text)
            
            result = detected_lang
            if is_mixed:
                result = f"{detected_lang}_mixed"
            
            # Log detection
            self.log_detection(text, result, primary_prob)
            
            return result
            
        except LangDetectException as e:
            print(f"⚠️ Language detection error: {e}")
            return "unknown"
        except Exception as e:
            print(f"❌ Unexpected error in language detection: {e}")
            return "unknown"
    
    def _is_code_mixed(self, text):
        """
        Detect if text contains multiple language scripts (code-mixing)
        
        Returns:
            bool: True if code-mixed, False otherwise
        """
        try:
            # Count characters in different Unicode ranges
            script_counts = {}
            
            for char in text:
                code_point = ord(char)
                
                # Check which script this character belongs to
                for lang, (start, end) in self.unicode_ranges.items():
                    if start <= code_point <= end:
                        script_counts[lang] = script_counts.get(lang, 0) + 1
                        break
            
            # Check if multiple scripts detected with meaningful counts
            if len(script_counts) >= 2:
                # More than one script present = code-mixing
                return True
            
            return False
            
        except Exception as e:
            print(f"⚠️ Code-mixing detection error: {e}")
            return False
    
    def detect_with_confidence(self, text):
        """
        Detect language and return confidence score
        
        Returns:
            dict: {'language': str, 'confidence': float, 'is_mixed': bool}
        """
        if not text or len(text.strip()) < 3:
            return {
                'language': 'unknown',
                'confidence': 0.0,
                'is_mixed': False
            }
        
        try:
            text = text.strip()
            
            # Get probabilities
            lang_probs = detect_langs(text)
            
            if not lang_probs:
                return {
                    'language': 'unknown',
                    'confidence': 0.0,
                    'is_mixed': False
                }
            
            primary_lang = lang_probs[0].lang
            primary_prob = lang_probs[0].prob
            
            # Check if confidence is too low (might be code-mixed)
            is_mixed = self._is_code_mixed(text) or primary_prob < 0.7
            
            return {
                'language': primary_lang,
                'confidence': primary_prob,
                'is_mixed': is_mixed,
                'all_probabilities': [(p.lang, p.prob) for p in lang_probs[:3]]
            }
            
        except Exception as e:
            print(f"⚠️ Error in confidence detection: {e}")
            return {
                'language': 'unknown',
                'confidence': 0.0,
                'is_mixed': False
            }
    
    def log_detection(self, text, language, confidence):
        """Log language detection for analytics"""
        self.language_history.append({
            'text': text[:50] + '...' if len(text) > 50 else text,
            'language': language,
            'confidence': confidence
        })
        print(f"🌍 Detected: {language} (confidence: {confidence:.2f}) | Text: {text[:50]}...")
    
    def get_history(self):
        """Get language detection history"""
        return self.language_history
    
    def get_summary(self):
        """Get summary of detected languages"""
        if not self.language_history:
            return {}
        
        langs = [entry['language'] for entry in self.language_history]
        lang_counts = Counter(langs)
        
        return {
            'total_detections': len(self.language_history),
            'unique_languages': len(lang_counts),
            'language_distribution': dict(lang_counts),
            'most_common': lang_counts.most_common(3) if lang_counts else []
        }
    
    def clear_history(self):
        """Clear detection history"""
        self.language_history.clear()
        print("🗑️ Language detection history cleared")