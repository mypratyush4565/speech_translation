"""
Test Emotion Integration Module
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

from emotion_integration import EmotionIntegration


def test_emotion_loading():
    """Test 1: Emotion detector loads successfully"""
    print("\\n" + "="*60)
    print("TEST 1: Emotion Detector Loading")
    print("="*60)
    
    try:
        integrator = EmotionIntegration()
        print("✅ EmotionIntegration initialized")
        return True
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return False


def test_single_prediction():
    """Test 2: Single emotion prediction"""
    print("\\n" + "="*60)
    print("TEST 2: Single Prediction")
    print("="*60)
    
    integrator = EmotionIntegration()
    
    test_cases = [
        ("I am so happy today!", "joy"),
        ("This makes me really angry", "anger"),
        ("I'm feeling quite sad", "sadness"),
        ("I love this so much!", "love"),
        ("This is really scary", "fear"),
        ("Wow, what a surprise!", "surprise")
    ]
    
    passed = 0
    for text, expected_emotion in test_cases:
        result = integrator.predict(text)
        status = "✅" if result['emotion'] == expected_emotion else "⚠️"
        print(f"{status} '{text}' → {result['emotion']} "
              f"(expected: {expected_emotion}, "
              f"confidence: {result['confidence']:.1%}, "
              f"latency: {result['latency']:.3f}s)")
        
        if result['emotion'] == expected_emotion:
            passed += 1
    
    print(f"\\nPassed: {passed}/{len(test_cases)}")
    return passed >= len(test_cases) * 0.5  # 50% threshold


def test_latency():
    """Test 3: Latency < 100ms"""
    print("\\n" + "="*60)
    print("TEST 3: Latency Check")
    print("="*60)
    
    integrator = EmotionIntegration()
    
    # Warm up
    integrator.predict("warmup")
    
    # Test multiple predictions
    import time
    latencies = []
    
    texts = [
        "I am happy",
        "I am sad",
        "I am angry"
    ] * 3  # 9 total
    
    for text in texts:
        start = time.time()
        result = integrator.predict(text)
        latency = time.time() - start
        latencies.append(latency)
    
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    
    print(f"Average latency: {avg_latency*1000:.1f}ms")
    print(f"Max latency: {max_latency*1000:.1f}ms")
    
    status = "✅" if avg_latency < 0.1 else "⚠️"
    print(f"{status} Target: <100ms, Actual: {avg_latency*1000:.1f}ms")
    
    return avg_latency < 0.1


def test_caching():
    """Test 4: Caching works"""
    print("\\n" + "="*60)
    print("TEST 4: Caching")
    print("="*60)
    
    integrator = EmotionIntegration()
    
    # First prediction (not cached)
    text = "I am very happy today"
    result1 = integrator.predict(text)
    latency1 = result1['latency']
    
    # Second prediction (should be cached)
    result2 = integrator.predict(text)
    latency2 = result2['latency']
    
    print(f"First prediction: {latency1*1000:.1f}ms")
    print(f"Second prediction (cached): {latency2*1000:.1f}ms")
    
    stats = integrator.get_stats()
    print(f"\\nCache stats:")
    print(f"  Total predictions: {stats['total_predictions']}")
    print(f"  Cache hits: {stats['cache_hits']}")
    print(f"  Cache hit rate: {stats['cache_hit_rate']:.1%}")
    
    # Cache should be faster
    status = "✅" if latency2 < latency1 / 2 else "⚠️"
    print(f"{status} Cache is working")
    
    return latency2 < latency1 / 2


def main():
    print("\\n" + "#"*60)
    print("# EMOTION INTEGRATION TEST SUITE")
    print("#"*60)
    
    tests = [
        test_emotion_loading,
        test_single_prediction,
        test_latency,
        test_caching
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    # Summary
    print("\\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✅ ALL TESTS PASSED")
    elif passed >= total * 0.75:
        print("⚠️ MOST TESTS PASSED")
    else:
        print("❌ MANY TESTS FAILED")
    
    print("="*60 + "\\n")


if __name__ == "__main__":
    main()
