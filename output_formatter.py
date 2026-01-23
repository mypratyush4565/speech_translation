"""
Output Formatter
Formats transcription with emotion and style annotations
"""

import json
from typing import Dict, Any


class OutputFormatter:
    """
    Formats speech-to-text output with emotion and style annotations
    Supports multiple output formats: plain, annotated, JSON
    """
    
    def __init__(self, format_type='annotated'):
        """
        Args:
            format_type: 'plain', 'annotated', 'json', 'verbose'
        """
        self.format_type = format_type
    
    def format(self, 
               text: str,
               emotion_result: Dict[str, Any],
               style_result: Dict[str, Any],
               language: str = None,
               translation: str = None) -> str:
        """
        Format output with emotion and style information
        
        Args:
            text: Transcribed text
            emotion_result: Dict from EmotionIntegration
            style_result: Dict from StyleAnalyzer
            language: Detected language code
            translation: Translated text (optional)
        
        Returns:
            Formatted string
        """
        if self.format_type == 'plain':
            return self._format_plain(text)
        elif self.format_type == 'annotated':
            return self._format_annotated(text, emotion_result, style_result)
        elif self.format_type == 'json':
            return self._format_json(text, emotion_result, style_result, language, translation)
        elif self.format_type == 'verbose':
            return self._format_verbose(text, emotion_result, style_result, language, translation)
        else:
            return text
    
    def _format_plain(self, text: str) -> str:
        """Plain text, no annotations"""
        return text
    
    def _format_annotated(self, text: str, emotion: Dict, style: Dict) -> str:
        """
        Annotated format with emotion and style markers
        Example: "[JOY:0.85] I'm so happy! [FAST]"
        """
        parts = []
        
        # Add emotion tag
        if emotion and emotion.get('emotion') != 'neutral':
            emotion_tag = f"[{emotion['emotion'].upper()}:{emotion['intensity']:.2f}]"
            parts.append(emotion_tag)
        
        # Add text
        parts.append(text)
        
        # Add style markers
        if style and style.get('style_markers'):
            for marker in style['style_markers']:
                parts.append(f"[{marker}]")
        
        return " ".join(parts)
    
    def _format_json(self, text: str, emotion: Dict, style: Dict, 
                     language: str = None, translation: str = None) -> str:
        """JSON format with all information"""
        output = {
            'text': text,
            'language': language,
            'emotion': {
                'label': emotion.get('emotion', 'unknown'),
                'intensity': emotion.get('intensity', 0.0),
                'confidence': emotion.get('confidence', 0.0)
            },
            'style': {
                'speaking_rate': style.get('speaking_rate', 0.0),
                'speaking_rate_label': style.get('speaking_rate_label', 'unknown'),
                'num_pauses': style.get('num_pauses', 0),
                'markers': style.get('style_markers', [])
            }
        }
        
        if translation:
            output['translation'] = translation
        
        return json.dumps(output, indent=2)
    
    def _format_verbose(self, text: str, emotion: Dict, style: Dict,
                        language: str = None, translation: str = None) -> str:
        """Verbose format with detailed information"""
        lines = []
        
        # Main text
        lines.append(f"📝 Text: {text}")
        
        # Language
        if language:
            lines.append(f"🌍 Language: {language}")
        
        # Emotion
        if emotion:
            emotion_str = (
                f"😊 Emotion: {emotion.get('emotion', 'unknown')} "
                f"(intensity: {emotion.get('intensity', 0):.2f}, "
                f"confidence: {emotion.get('confidence', 0):.1%})"
            )
            lines.append(emotion_str)
        
        # Style
        if style:
            style_str = (
                f"🗣️ Style: {style.get('speaking_rate', 0):.0f} WPM "
                f"({style.get('speaking_rate_label', 'unknown')})"
            )
            if style.get('num_pauses', 0) > 0:
                style_str += f", {style['num_pauses']} pause(s)"
            lines.append(style_str)
        
        # Translation
        if translation:
            lines.append(f"🔄 Translation: {translation}")
        
        return "\n".join(lines)
    
    def format_with_latency(self, formatted_text: str, latency: float) -> str:
        """Add latency information to formatted output"""
        latency_indicator = "✅" if latency < 2.5 else "⚠️"
        return f"{formatted_text}\n{latency_indicator} Latency: {latency:.2f}s"


# Quick test
if __name__ == "__main__":
    print("Testing Output Formatter...\n")
    
    # Mock data
    text = "I'm so excited about this project!"
    emotion = {
        'emotion': 'joy',
        'intensity': 0.87,
        'confidence': 0.94
    }
    style = {
        'speaking_rate': 190,
        'speaking_rate_label': 'fast',
        'num_pauses': 1,
        'style_markers': ['FAST', 'PAUSE']
    }
    
    # Test different formats
    print("=" * 60)
    print("PLAIN FORMAT:")
    print("=" * 60)
    formatter = OutputFormatter('plain')
    print(formatter.format(text, emotion, style))
    
    print("\n" + "=" * 60)
    print("ANNOTATED FORMAT:")
    print("=" * 60)
    formatter = OutputFormatter('annotated')
    output = formatter.format(text, emotion, style)
    print(output)
    print(formatter.format_with_latency(output, 2.1))
    
    print("\n" + "=" * 60)
    print("JSON FORMAT:")
    print("=" * 60)
    formatter = OutputFormatter('json')
    print(formatter.format(text, emotion, style, language='en'))
    
    print("\n" + "=" * 60)
    print("VERBOSE FORMAT:")
    print("=" * 60)
    formatter = OutputFormatter('verbose')
    print(formatter.format(text, emotion, style, language='en'))
