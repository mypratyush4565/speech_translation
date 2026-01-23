"""
Test Style Analyzer
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from style_analyzer import StyleAnalyzer


def test_basic_analysis():
    """Test 1: Basic style analysis"""
    print("\\n" + "="*60)
    print("TEST 1: Basic Style Analysis")
    print("="*60)
    
    analyzer = StyleAnalyzer()
    
    # Mock Whisper result with word timestamps
    mock_result = {
        'text': 'Hello world this is a test',
        'segments': [
            {
                'start': 0.0,
                'end': 2.5,
                'text': 'Hello world this is a test',
                'words': [
                    {'word': 'Hello', 'start': 0.0, 'end': 0.3},
                    {'word': 'world', 'start': 0.4, 'end': 0.7},
                    {'word': 'this', 'start': 1.5, 'end': 1.7},  # Pause before
                    {'word': 'is', 'start': 1.8, 'end': 1.9},
                    {'word': 'a', 'start': 2.0, 'end': 2.1},
                    {'word': 'test', 'start': 2.2, 'end': 2.5}
                ]
            }
        ]
    }
    
    style = analyzer.analyze(mock_result)
    
    print(f"Speaking rate: {style['speaking_rate']:.1f} WPM ({style['speaking_rate_label']})")
    print(f"Word count: {style['word_count']}")
    print(f"Pauses: {style['num_pauses']}")
    print(f"Style markers: {style['style_markers']}")
    print(f"\\nSummary: {analyzer.format_summary(style)}")
    
    # Check basic requirements
    has_rate = style['speaking_rate'] > 0
    has_words = style['word_count'] > 0
    
    status = "✅" if (has_rate and has_words) else "❌"
    print(f"{status} Basic analysis working")
    
    return has_rate and has_words


def test_fast_speech():
    """Test 2: Fast speech detection"""
    print("\\n" + "="*60)
    print("TEST 2: Fast Speech Detection")
    print("="*60)
    
    analyzer = StyleAnalyzer()
    
    # Fast speech: 10 words in 2 seconds = 300 WPM
    mock_result = {
        'text': 'one two three four five six seven eight nine ten',
        'segments': [
            {
                'start': 0.0,
                'end': 2.0,
                'text': 'one two three four five six seven eight nine ten'
            }
        ]
    }
    
    style = analyzer.analyze(mock_result)
    
    print(f"Speaking rate: {style['speaking_rate']:.1f} WPM")
    print(f"Label: {style['speaking_rate_label']}")
    
    is_fast = style['speaking_rate_label'] == 'fast'
    status = "✅" if is_fast else "❌"
    print(f"{status} Fast speech detected correctly")
    
    return is_fast


def test_slow_speech():
    """Test 3: Slow speech detection"""
    print("\\n" + "="*60)
    print("TEST 3: Slow Speech Detection")
    print("="*60)
    
    analyzer = StyleAnalyzer()
    
    # Slow speech: 3 words in 3 seconds = 60 WPM
    mock_result = {
        'text': 'slow speech test',
        'segments': [
            {
                'start': 0.0,
                'end': 3.0,
                'text': 'slow speech test'
            }
        ]
    }
    
    style = analyzer.analyze(mock_result)
    
    print(f"Speaking rate: {style['speaking_rate']:.1f} WPM")
    print(f"Label: {style['speaking_rate_label']}")
    
    is_slow = style['speaking_rate_label'] == 'slow'
    status = "✅" if is_slow else "❌"
    print(f"{status} Slow speech detected correctly")
    
    return is_slow


def test_pause_detection():
    """Test 4: Pause detection"""
    print("\\n" + "="*60)
    print("TEST 4: Pause Detection")
    print("="*60)
    
    analyzer = StyleAnalyzer()
    
    # Speech with clear pause
    mock_result = {
        'text': 'Hello pause detected',
        'segments': [
            {
                'start': 0.0,
                'end': 3.0,
                'text': 'Hello pause detected',
                'words': [
                    {'word': 'Hello', 'start': 0.0, 'end': 0.5},
                    # Long pause here (1.5s gap)
                    {'word': 'pause', 'start': 2.0, 'end': 2.3},
                    {'word': 'detected', 'start': 2.4, 'end': 3.0}
                ]
            }
        ]
    }
    
    style = analyzer.analyze(mock_result)
    
    print(f"Pauses detected: {style['num_pauses']}")
    print(f"Pause positions: {style['pause_positions']}")
    
    has_pause = style['num_pauses'] > 0
    status = "✅" if has_pause else "❌"
    print(f"{status} Pause detection working")
    
    return has_pause


def main():
    print("\\n" + "#"*60)
    print("# STYLE ANALYZER TEST SUITE")
    print("#"*60)
    
    tests = [
        test_basic_analysis,
        test_fast_speech,
        test_slow_speech,
        test_pause_detection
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
    else:
        print("⚠️ SOME TESTS FAILED")
    
    print("="*60 + "\\n")


if __name__ == "__main__":
    main()
