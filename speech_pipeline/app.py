from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import base64
import os
import tempfile

# Import your pipeline components
from transcription import WhisperTranscriber
from language_detector import LanguageDetector
from translator import Translator

# Set cache directory
cache_dir = os.path.join(tempfile.gettempdir(), 'speech_pipeline_cache')
os.makedirs(cache_dir, exist_ok=True)
os.environ['XDG_CACHE_HOME'] = cache_dir
os.environ['HF_HOME'] = cache_dir

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Initialize components globally (load once)
print("🚀 Initializing pipeline components...")
transcriber = WhisperTranscriber(model_size="base", device="cpu")
lang_detector = LanguageDetector()
translator = Translator()
print("✅ Pipeline ready!\n")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "Backend is running"})

@app.route('/translate', methods=['POST'])
def translate_text():
    """
    Endpoint to translate text
    Expects: {'text': str, 'source_lang': str, 'target_lang': str}
    Returns: {'translation': str, 'source_lang': str, 'target_lang': str}
    """
    try:
        data = request.json
        
        text = data.get('text', '')
        source_lang = data.get('source_lang', 'en')
        target_lang = data.get('target_lang', 'es')
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        print(f"🔄 Translating: '{text[:50]}...' ({source_lang} → {target_lang})")
        
        # Detect language if not provided or auto
        if source_lang == 'auto' or not source_lang:
            lang_info = lang_detector.detect_with_confidence(text)
            source_lang = lang_info['language']
            print(f"🌍 Detected language: {source_lang}")
        
        # Translate
        translation = translator.translate_with_fallback(text, source_lang, target_lang)
        
        if not translation:
            return jsonify({
                "error": f"Translation not available for {source_lang} → {target_lang}"
            }), 400
        
        print(f"✅ Translation: {translation}")
        
        return jsonify({
            "translation": translation,
            "source_lang": source_lang,
            "target_lang": target_lang
        })
        
    except Exception as e:
        print(f"❌ Translation error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/supported_languages', methods=['GET'])
def get_supported_languages():
    """Get list of supported language pairs"""
    supported_pairs = translator.get_supported_pairs()
    
    return jsonify({
        "supported_pairs": supported_pairs,
        "languages": {
            "en": "English",
            "hi": "Hindi",
            "es": "Spanish",
            "fr": "French",
            "de": "German",
            "ta": "Tamil",
            "te": "Telugu",
            "ml": "Malayalam",
            "kn": "Kannada"
        }
    })

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 EMOTION-PRESERVING TRANSLATION SERVER")
    print("="*70)
    print("Backend: http://localhost:5000")
    print("Endpoints:")
    print("  - POST /translate - Translate text")
    print("  - GET /supported_languages - Get supported language pairs")
    print("  - GET /health - Health check")
    print("="*70 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)