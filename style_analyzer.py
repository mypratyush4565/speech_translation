"""
Speaking Style Analyzer
Extracts speaking patterns from Whisper transcription segments
"""

import numpy as np
from typing import List, Dict, Any


class StyleAnalyzer:
    """
    Analyzes speaking style from Whisper transcription segments
    Extracts: speaking rate, pauses, emphasis, rhythm
    """
    
    def __init__(self):
        # Thresholds for style detection
        self.PAUSE_THRESHOLD = 0.5  # seconds between words to count as pause
        self.FAST_SPEECH_WPM = 180  # words per minute threshold for "fast"
        self.SLOW_SPEECH_WPM = 100  # words per minute threshold for "slow"
        
    def analyze(self, transcription_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze speaking style from Whisper transcription result
        
        Args:
            transcription_result: Dict with 'text', 'segments', etc from Whisper
        
        Returns:
            dict: {
                'speaking_rate': float,  # words per minute
                'speaking_rate_label': str,  # 'fast', 'normal', 'slow'
                'num_pauses': int,
                'pause_positions': list,  # word indices where pauses occur
                'total_duration': float,  # seconds
                'word_count': int,
                'style_markers': list  # e.g., ['FAST', 'PAUSE']
            }
        """
        segments = transcription_result.get('segments', [])
        text = transcription_result.get('text', '').strip()
        
        if not segments or not text:
            return self._empty_result()
        
        # Extract timing information
        word_timings = self._extract_word_timings(segments)
        
        if not word_timings:
            return self._empty_result()
        
        # Calculate speaking rate
        total_duration = word_timings[-1]['end'] - word_timings[0]['start']
        word_count = len(word_timings)
        
        if total_duration > 0:
            speaking_rate = (word_count / total_duration) * 60  # words per minute
        else:
            speaking_rate = 0
        
        # Classify speaking rate
        if speaking_rate > self.FAST_SPEECH_WPM:
            rate_label = 'fast'
        elif speaking_rate < self.SLOW_SPEECH_WPM:
            rate_label = 'slow'
        else:
            rate_label = 'normal'
        
        # Detect pauses
        pauses = self._detect_pauses(word_timings)
        
        # Generate style markers
        markers = []
        if rate_label == 'fast':
            markers.append('FAST')
        elif rate_label == 'slow':
            markers.append('SLOW')
        
        if pauses['count'] > 0:
            markers.append('PAUSE')
        
        return {
            'speaking_rate': speaking_rate,
            'speaking_rate_label': rate_label,
            'num_pauses': pauses['count'],
            'pause_positions': pauses['positions'],
            'total_duration': total_duration,
            'word_count': word_count,
            'style_markers': markers,
            'word_timings': word_timings  # Include for debugging
        }
    
    def _extract_word_timings(self, segments: List[Dict]) -> List[Dict]:
        """Extract word-level timings from segments"""
        word_timings = []
        
        for segment in segments:
            # Check if segment has word-level timestamps
            if 'words' in segment:
                for word_info in segment['words']:
                    word_timings.append({
                        'word': word_info.get('word', '').strip(),
                        'start': word_info.get('start', 0),
                        'end': word_info.get('end', 0)
                    })
            else:
                # Fallback: use segment-level timing
                text = segment.get('text', '').strip()
                words = text.split()
                start_time = segment.get('start', 0)
                end_time = segment.get('end', 0)
                duration = end_time - start_time
                
                if len(words) > 0:
                    time_per_word = duration / len(words)
                    for i, word in enumerate(words):
                        word_start = start_time + (i * time_per_word)
                        word_end = word_start + time_per_word
                        word_timings.append({
                            'word': word,
                            'start': word_start,
                            'end': word_end
                        })
        
        return word_timings
    
    def _detect_pauses(self, word_timings: List[Dict]) -> Dict:
        """Detect pauses between words"""
        pauses = {
            'count': 0,
            'positions': [],
            'durations': []
        }
        
        for i in range(len(word_timings) - 1):
            gap = word_timings[i + 1]['start'] - word_timings[i]['end']
            
            if gap > self.PAUSE_THRESHOLD:
                pauses['count'] += 1
                pauses['positions'].append(i)
                pauses['durations'].append(gap)
        
        return pauses
    
    def _empty_result(self) -> Dict:
        """Return empty result for cases with no valid data"""
        return {
            'speaking_rate': 0.0,
            'speaking_rate_label': 'unknown',
            'num_pauses': 0,
            'pause_positions': [],
            'total_duration': 0.0,
            'word_count': 0,
            'style_markers': [],
            'word_timings': []
        }
    
    def format_summary(self, style_result: Dict) -> str:
        """Format style analysis as human-readable summary"""
        if style_result['word_count'] == 0:
            return "No style information available"
        
        summary_parts = [
            f"Speaking rate: {style_result['speaking_rate']:.0f} WPM ({style_result['speaking_rate_label']})",
            f"Word count: {style_result['word_count']}",
            f"Duration: {style_result['total_duration']:.1f}s"
        ]
        
        if style_result['num_pauses'] > 0:
            summary_parts.append(f"Pauses: {style_result['num_pauses']}")
        
        return " | ".join(summary_parts)


# Quick test
if __name__ == "__main__":
    print("Testing Style Analyzer...")
    
    # Create mock Whisper result with segments
    mock_result = {
        'text': 'Hello world this is a test',
        'segments': [
            {
                'start': 0.0,
                'end': 2.0,
                'text': 'Hello world this is a test',
                'words': [
                    {'word': 'Hello', 'start': 0.0, 'end': 0.4},
                    {'word': 'world', 'start': 0.5, 'end': 0.9},
                    {'word': 'this', 'start': 1.5, 'end': 1.7},  # Pause before this
                    {'word': 'is', 'start': 1.8, 'end': 1.9},
                    {'word': 'a', 'start': 1.95, 'end': 2.0},
                    {'word': 'test', 'start': 2.05, 'end': 2.3}
                ]
            }
        ]
    }
    
    analyzer = StyleAnalyzer()
    style = analyzer.analyze(mock_result)
    
    print(f"\nStyle Analysis:")
    print(f"  Speaking rate: {style['speaking_rate']:.1f} WPM ({style['speaking_rate_label']})")
    print(f"  Word count: {style['word_count']}")
    print(f"  Pauses: {style['num_pauses']}")
    print(f"  Style markers: {style['style_markers']}")
    print(f"\nSummary: {analyzer.format_summary(style)}")
