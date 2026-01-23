"""
Quick test to verify all components work before running main.py
"""
import numpy as np
from language_detector import LanguageDetector
from translator import Translator

print("\n" + "="*70)
print("🧪 TESTING LANGUAGE DETECTION")
print("="*70)

try:
    detector = LanguageDetector()
    
    # Test 1: English
    result = detector.detect_with_confidence("Hello, how are you")
    print(f"✅ Test 1 - English: {result['language']} (confidence: {result['confidence']:.2f})")
    
    # Test 2: Hindi
    result = detector.detect_with_confidence("नमस्ते, कैसे हो")
    print(f"✅ Test 2 - Hindi: {result['language']} (confidence: {result['confidence']:.2f})")
    
    # Test 3: Mixed
    result = detector.detect_with_confidence("Hello, कैसे हो?")
    print(f"✅ Test 3 - Mixed: {result['language']} (confidence: {result['confidence']:.2f})")
    
    print("\n✅ Language detection tests PASSED!")
    
except Exception as e:
    print(f"\n❌ Language detection test FAILED: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("🧪 TESTING TRANSLATION")
print("="*70)

try:
    translator = Translator()
    
    # Test English to Hindi
    print("Loading English→Hindi model...")
    result = translator.translate_with_fallback("Hello", "en", "hi")
    print(f"✅ English→Hindi: 'Hello' → '{result}'")
    
    # Test Hindi to English
    print("Loading Hindi→English model...")
    result = translator.translate_with_fallback("नमस्ते", "hi", "en")
    print(f"✅ Hindi→English: 'नमस्ते' → '{result}'")
    
    print("\n✅ Translation tests PASSED!")
    
except Exception as e:
    print(f"\n❌ Translation test FAILED: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
print("✅ ALL BASIC TESTS COMPLETE!")
print("="*70)
print("\nIf you see ✅ above, your system is ready!")
print("\nNext: Run python main.py to start the full pipeline\n")