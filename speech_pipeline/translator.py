from transformers import MarianMTModel, MarianTokenizer
import time

# FIX: Map language pairs to actual available MarianMT models
MODEL_MAPPINGS = {
    ('en', 'hi'): 'Helsinki-NLP/opus-mt-en-hi',
    ('hi', 'en'): 'Helsinki-NLP/opus-mt-hi-en',
    ('en', 'ta'): 'Helsinki-NLP/opus-mt-en-dra',  # Dravidian languages
    ('ta', 'en'): 'Helsinki-NLP/opus-mt-dra-en',
    ('en', 'te'): 'Helsinki-NLP/opus-mt-en-dra',
    ('te', 'en'): 'Helsinki-NLP/opus-mt-dra-en',
    ('en', 'ml'): 'Helsinki-NLP/opus-mt-en-dra',
    ('ml', 'en'): 'Helsinki-NLP/opus-mt-dra-en',
    ('en', 'kn'): 'Helsinki-NLP/opus-mt-en-dra',
    ('kn', 'en'): 'Helsinki-NLP/opus-mt-dra-en',
    ('en', 'es'): 'Helsinki-NLP/opus-mt-en-es',
    ('es', 'en'): 'Helsinki-NLP/opus-mt-es-en',
    ('en', 'fr'): 'Helsinki-NLP/opus-mt-en-fr',
    ('fr', 'en'): 'Helsinki-NLP/opus-mt-fr-en',
    ('en', 'de'): 'Helsinki-NLP/opus-mt-en-de',
    ('de', 'en'): 'Helsinki-NLP/opus-mt-de-en',
    ('ko', 'en'): 'Helsinki-NLP/opus-mt-ko-en',
    ('ja', 'en'): 'Helsinki-NLP/opus-mt-jap-en',
    ('zh', 'en'): 'Helsinki-NLP/opus-mt-zh-en',
    ('en', 'zh'): 'Helsinki-NLP/opus-mt-en-zh',
}

class Translator:
    def __init__(self):
        self.models = {}
        self.tokenizers = {}
        self.translation_history = []
        
    def is_pair_supported(self, src_lang, tgt_lang):
        """Check if language pair is supported"""
        return (src_lang, tgt_lang) in MODEL_MAPPINGS
    
    def get_supported_pairs(self):
        """Get list of supported language pairs"""
        return list(MODEL_MAPPINGS.keys())
    
    def get_model_name(self, src_lang, tgt_lang):
        """Get the correct model name for language pair"""
        return MODEL_MAPPINGS.get((src_lang, tgt_lang))
    
    def load_translation_model(self, src_lang, tgt_lang):
        """
        Load MarianMT model for specific language pair
        
        Args:
            src_lang: Source language code (e.g., 'hi')
            tgt_lang: Target language code (e.g., 'en')
        
        Returns:
            bool: True if model loaded successfully, False otherwise
        """
        # FIX: Validate language pair first
        if not self.is_pair_supported(src_lang, tgt_lang):
            print(f"❌ Unsupported language pair: {src_lang}→{tgt_lang}")
            print(f"   Supported pairs: {list(MODEL_MAPPINGS.keys())[:10]}...")
            return False
        
        model_name = self.get_model_name(src_lang, tgt_lang)
        key = f"{src_lang}-{tgt_lang}"
        
        if key not in self.models:
            try:
                print(f"📥 Loading translation model: {model_name}")
                
                # Load tokenizer
                self.tokenizers[key] = MarianTokenizer.from_pretrained(model_name)
                
                # Load model
                self.models[key] = MarianMTModel.from_pretrained(model_name)
                
                print(f"✅ Translation model loaded: {key}")
                return True
                
            except Exception as e:
                print(f"❌ Failed to load {model_name}: {e}")
                print(f"   This model might not exist. Try: pip install transformers torch sentencepiece")
                return False
        else:
            print(f"✅ Using cached translation model: {key}")
            return True
    
    def translate(self, text, src_lang, tgt_lang):
        """
        Translate text from src_lang to tgt_lang
        
        Args:
            text: Text to translate
            src_lang: Source language code
            tgt_lang: Target language code
        
        Returns:
            str: Translated text, or None if translation failed
        """
        if not text or len(text.strip()) == 0:
            return ""
        
        key = f"{src_lang}-{tgt_lang}"
        
        # FIX: Validate language pair first
        if not self.is_pair_supported(src_lang, tgt_lang):
            print(f"⚠️ Translation pair {src_lang}→{tgt_lang} not supported")
            return None
        
        # Load model if not already loaded
        if not self.load_translation_model(src_lang, tgt_lang):
            return None
        
        start_time = time.time()
        
        try:
            text = text.strip()
            
            # Tokenize
            inputs = self.tokenizers[key](
                text,
                return_tensors="pt",
                padding=True,
                max_length=512,
                truncation=True
            )
            
            # Translate
            translated = self.models[key].generate(**inputs, max_length=512)
            
            # Decode
            result = self.tokenizers[key].decode(
                translated[0],
                skip_special_tokens=True
            )
            
            latency = time.time() - start_time
            
            # Log translation
            self.translation_history.append({
                'source_text': text[:50] + '...' if len(text) > 50 else text,
                'translated_text': result[:50] + '...' if len(result) > 50 else result,
                'src_lang': src_lang,
                'tgt_lang': tgt_lang,
                'latency': latency
            })
            
            print(f"⏱ Translation latency: {latency:.2f}s")
            
            return result
            
        except Exception as e:
            print(f" Translation error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def translate_with_fallback(self, text, src_lang, tgt_lang):
        """
        Translate with fallback to source text if translation unavailable
        
        Returns:
            str: Translated text or original text as fallback
        """
        if src_lang == tgt_lang:
            return text
        
        # Try direct translation
        result = self.translate(text, src_lang, tgt_lang)
        
        if result is None or result == text:
            # If translation failed or returned same text, try alternative routes
            print(f" Direct translation failed. Attempting alternative...")
            
            # For unsupported pairs, try English as intermediate
            if src_lang != 'en' and tgt_lang != 'en':
                # Try src -> en -> tgt
                if self.is_pair_supported(src_lang, 'en'):
                    intermediate = self.translate(text, src_lang, 'en')
                    if intermediate and self.is_pair_supported('en', tgt_lang):
                        result = self.translate(intermediate, 'en', tgt_lang)
                        if result:
                            return result
            
            # Final fallback: return original with language tag
            print(f" Using original text as fallback for {src_lang}→{tgt_lang}")
            return f"[{src_lang}] {text}"
        
        return result
    
    def get_history(self):
        """Get translation history"""
        return self.translation_history
    
    def get_summary(self):
        """Get summary of translations performed"""
        if not self.translation_history:
            return {
                'total_translations': 0,
                'average_latency': 0,
                'total_latency': 0,
                'language_pairs': {},
                'supported_pairs': self.get_supported_pairs()
            }
        
        total_translations = len(self.translation_history)
        total_latency = sum(entry['latency'] for entry in self.translation_history)
        avg_latency = total_latency / total_translations if total_translations > 0 else 0
        
        # Count by language pair
        pair_counts = {}
        for entry in self.translation_history:
            pair = f"{entry['src_lang']}→{entry['tgt_lang']}"
            pair_counts[pair] = pair_counts.get(pair, 0) + 1
        
        return {
            'total_translations': total_translations,
            'average_latency': avg_latency,
            'total_latency': total_latency,
            'language_pairs': pair_counts,
            'supported_pairs': self.get_supported_pairs()
        }
    
    def clear_history(self):
        """Clear translation history"""
        self.translation_history.clear()
        print("Translation history cleared")
    
    def clear_cache(self):
        """Clear loaded models to free memory"""
        self.models.clear()
        self.tokenizers.clear()
        print("Translation model cache cleared")