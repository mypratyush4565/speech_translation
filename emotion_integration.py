"""
Emotion Integration Module
Efficient wrapper for integrating emotion detection into the speech pipeline
"""

import time
from pathlib import Path
import sys

# Add emotion_detection to path
emotion_path = Path(__file__).parent / "emotion_detection"
if str(emotion_path) not in sys.path:
    sys.path.insert(0, str(emotion_path))


class EmotionIntegration:
    """
    Lazy-loading emotion detector with caching and batch support
    Optimized for real-time speech pipeline integration
    """
    
    def __init__(self, model_path="emotion_detection/checkpoints/best_emotion_model.pth"):
        self.model_path = model_path
        self.detector = None
        self._cache = {}  # Simple text -> result cache
        self._cache_size = 100  # Max cache entries
        self.stats = {
            'total_predictions': 0,
            'cache_hits': 0,
            'total_latency': 0.0
        }
    
    def _load_detector(self):
        """Lazy load the emotion detector"""
        if self.detector is None:
            try:
                from emotion_api import EmotionDetector
                print("📦 Loading emotion model...")
                self.detector = EmotionDetector(self.model_path)
                print("✅ Emotion detector ready")
            except Exception as e:
                print(f"❌ Failed to load emotion detector: {e}")
                raise
    
    def predict(self, text, use_cache=True):
        """
        Predict emotion from text with optional caching
        
        Args:
            text (str): Input text
            use_cache (bool): Whether to use cache
        
        Returns:
            dict: {
                'emotion': str,
                'emotion_id': int,
                'intensity': float,
                'confidence': float,
                'latency': float
            }
        """
        if not text or not text.strip():
            return {
                'emotion': 'neutral',
                'emotion_id': -1,
                'intensity': 0.0,
                'confidence': 0.0,
                'latency': 0.0
            }
        
        # Check cache
        text_key = text.strip().lower()
        if use_cache and text_key in self._cache:
            self.stats['cache_hits'] += 1
            result = self._cache[text_key].copy()
            result['latency'] = 0.0  # Cache hit is instant
            return result
        
        # Ensure detector is loaded
        self._load_detector()
        
        # Predict
        start_time = time.time()
        try:
            result = self.detector.predict(text)
            latency = time.time() - start_time
            
            # Add latency to result
            result['latency'] = latency
            
            # Update stats
            self.stats['total_predictions'] += 1
            self.stats['total_latency'] += latency
            
            # Cache result (if cache not full)
            if use_cache and len(self._cache) < self._cache_size:
                self._cache[text_key] = result.copy()
            
            return result
            
        except Exception as e:
            print(f"❌ Emotion prediction error: {e}")
            return {
                'emotion': 'unknown',
                'emotion_id': -1,
                'intensity': 0.0,
                'confidence': 0.0,
                'latency': time.time() - start_time,
                'error': str(e)
            }
    
    def predict_batch(self, texts):
        """
        Predict emotions for multiple texts
        
        Args:
            texts (list): List of text strings
        
        Returns:
            list: List of prediction dictionaries
        """
        return [self.predict(text) for text in texts]
    
    def clear_cache(self):
        """Clear the prediction cache"""
        self._cache.clear()
        print(f"🗑️ Emotion cache cleared")
    
    def get_stats(self):
        """Get prediction statistics"""
        avg_latency = (
            self.stats['total_latency'] / self.stats['total_predictions']
            if self.stats['total_predictions'] > 0
            else 0.0
        )
        
        cache_hit_rate = (
            self.stats['cache_hits'] / (self.stats['total_predictions'] + self.stats['cache_hits'])
            if (self.stats['total_predictions'] + self.stats['cache_hits']) > 0
            else 0.0
        )
        
        return {
            'total_predictions': self.stats['total_predictions'],
            'cache_hits': self.stats['cache_hits'],
            'cache_hit_rate': cache_hit_rate,
            'average_latency': avg_latency,
            'total_latency': self.stats['total_latency']
        }


# Quick test
if __name__ == "__main__":
    print("Testing Emotion Integration...")
    
    integrator = EmotionIntegration()
    
    # Test single prediction
    result = integrator.predict("I am so happy today!")
    print(f"\nTest 1: {result['emotion']} (confidence: {result['confidence']:.2%}, latency: {result['latency']:.3f}s)")
    
    # Test cache
    result2 = integrator.predict("I am so happy today!")
    print(f"Test 2 (cached): {result2['emotion']} (latency: {result2['latency']:.3f}s)")
    
    # Test batch
    texts = [
        "This makes me angry",
        "I feel sad",
        "What a surprise!"
    ]
    results = integrator.predict_batch(texts)
    print(f"\nBatch test: {len(results)} predictions")
    for text, res in zip(texts, results):
        print(f"  - '{text}' → {res['emotion']}")
    
    # Print stats
    stats = integrator.get_stats()
    print(f"\nStats: {stats}")
