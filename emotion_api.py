"""
Emotion Detection API - For Team Integration
Usage: from emotion_api import EmotionDetector
"""

import torch
import torch.nn as nn

# ==================== MODEL ARCHITECTURE ====================
class SimpleEmotionModel(nn.Module):
    def __init__(self, vocab_size=30000, num_emotions=6):
        super().__init__()
        
        self.embedding = nn.Embedding(vocab_size, 256)
        self.lstm = nn.LSTM(256, 128, num_layers=2, batch_first=True, dropout=0.3, bidirectional=True)
        
        self.feature_net = nn.Sequential(
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.2)
        )
        
        self.emotion_head = nn.Linear(64, num_emotions)
        self.intensity_head = nn.Sequential(
            nn.Linear(64, 1),
            nn.Sigmoid()
        )
    
    def forward(self, text_indices):
        embedded = self.embedding(text_indices)
        lstm_out, (h_n, c_n) = self.lstm(embedded)
        pooled = torch.cat([h_n[-2], h_n[-1]], dim=1)
        features = self.feature_net(pooled)
        emotion_logits = self.emotion_head(features)
        intensity = self.intensity_head(features).squeeze(1)
        return emotion_logits, intensity

# ==================== TOKENIZER ====================
class SimpleTokenizer:
    def __init__(self, vocab, max_length=100):
        self.vocab = vocab
        self.max_length = max_length
    
    def encode(self, text):
        tokens = [self.vocab.get(word.lower(), 0) for word in text.split()]
        if len(tokens) < self.max_length:
            tokens = tokens + [0] * (self.max_length - len(tokens))
        else:
            tokens = tokens[:self.max_length]
        return torch.LongTensor(tokens)

# ==================== EMOTION DETECTOR ====================
EMOTION_LABELS = ['sadness', 'joy', 'love', 'anger', 'fear', 'surprise']

class EmotionDetector:
    """
    Easy-to-use Emotion Detection API
    
    Usage:
        detector = EmotionDetector('checkpoints/best_emotion_model.pth')
        result = detector.predict("I am so happy today!")
        print(result)  # {'emotion': 'joy', 'intensity': 0.85, 'confidence': 0.92}
    """
    
    def __init__(self, model_path='checkpoints/best_emotion_model.pth'):
        self.device = torch.device('cpu')
        
        # Load checkpoint
        checkpoint = torch.load(model_path, map_location=self.device)
        
        # Initialize tokenizer
        self.tokenizer = SimpleTokenizer(
            vocab=checkpoint['tokenizer_vocab'],
            max_length=100
        )
        
        # Initialize model
        self.model = SimpleEmotionModel(
            vocab_size=checkpoint['vocab_size'],
            num_emotions=6
        ).to(self.device)
        
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()
        
        print(f"✓ Emotion Model Loaded")
        print(f"  - F1 Score: {checkpoint['f1_score']:.3f}")
        print(f"  - Accuracy: {checkpoint['accuracy']:.3f}")
    
    def predict(self, text):
        """
        Predict emotion from text
        
        Args:
            text (str): Input text to analyze
        
        Returns:
            dict: {
                'emotion': str,        # Emotion label
                'emotion_id': int,     # Emotion ID (0-5)
                'intensity': float,    # Intensity (0-1)
                'confidence': float    # Confidence (0-1)
            }
        """
        # Tokenize
        text_tensor = self.tokenizer.encode(text).unsqueeze(0).to(self.device)
        
        # Predict
        with torch.no_grad():
            emotion_logits, intensity = self.model(text_tensor)
            probs = torch.softmax(emotion_logits, dim=1).cpu().numpy()[0]
            emotion_id = probs.argmax()
            confidence = float(probs[emotion_id])
            intensity_val = float(intensity.cpu().item())
        
        return {
            'emotion': EMOTION_LABELS[emotion_id],
            'emotion_id': int(emotion_id),
            'intensity': intensity_val,
            'confidence': confidence,
            'all_probabilities': {
                EMOTION_LABELS[i]: float(probs[i]) for i in range(6)
            }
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


# ==================== DEMO ====================
if __name__ == "__main__":
    # Initialize detector
    detector = EmotionDetector()
    
    # Test examples
    test_texts = [
        "I am so happy today!",
        "This makes me really angry",
        "I'm feeling quite sad",
        "I love this so much!",
        "This is really scary",
        "Wow, what a surprise!"
    ]
    
    print("\n" + "="*60)
    print("EMOTION DETECTION DEMO")
    print("="*60)
    
    for text in test_texts:
        result = detector.predict(text)
        print(f"\nText: '{text}'")
        print(f"  Emotion: {result['emotion']}")
        print(f"  Intensity: {result['intensity']:.2f}")
        print(f"  Confidence: {result['confidence']:.2%}")