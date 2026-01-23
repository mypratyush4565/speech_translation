"""
Fast Emotion Detection Model - Ready to Train
Run: python train_emotion_model.py
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import torchaudio
from transformers import Wav2Vec2Model, Wav2Vec2Processor
from datasets import load_from_disk
from sklearn.metrics import accuracy_score, f1_score
from tqdm import tqdm
import numpy as np
import os

# ==================== CONFIGURATION ====================
CONFIG = {
    'sample_rate': 16000,
    'max_length': 3,  # seconds
    'batch_size': 16,
    'epochs': 15,
    'learning_rate': 1e-4,
    'num_emotions': 6,  # emotion dataset has 6 emotions
    'device': 'cuda' if torch.cuda.is_available() else 'cpu'
}

# Emotion dataset labels
EMOTION_LABELS = ['sadness', 'joy', 'love', 'anger', 'fear', 'surprise']

# ==================== DATASET ====================
class EmotionDataset(Dataset):
    def __init__(self, hf_dataset, max_length):
        self.dataset = hf_dataset
        self.max_length = max_length
        self.target_samples = CONFIG['sample_rate'] * max_length
    
    def __len__(self):
        return len(self.dataset)
    
    def __getitem__(self, idx):
        item = self.dataset[idx]
        
        # Get text and label
        text = item['text']
        label = item['label']
        
        # For this text-based emotion dataset, we'll create a simple intensity
        # based on text length (you can improve this later)
        intensity = min(len(text) / 200.0, 1.0)
        
        return {
            'text': text,
            'emotion': label,
            'intensity': intensity
        }

# ==================== TEXT-BASED MODEL (Simpler for this dataset) ====================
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
        
        # Use last hidden state
        pooled = torch.cat([h_n[-2], h_n[-1]], dim=1)
        
        features = self.feature_net(pooled)
        
        emotion_logits = self.emotion_head(features)
        intensity = self.intensity_head(features).squeeze(1)
        
        return emotion_logits, intensity

# ==================== SIMPLE TEXT TOKENIZER ====================
class SimpleTokenizer:
    def __init__(self, max_length=100):
        self.max_length = max_length
        self.vocab = {}
        self.vocab_size = 1
    
    def build_vocab(self, texts):
        for text in texts:
            for word in text.lower().split():
                if word not in self.vocab:
                    self.vocab[word] = self.vocab_size
                    self.vocab_size += 1
    
    def encode(self, text):
        tokens = [self.vocab.get(word.lower(), 0) for word in text.split()]
        
        # Pad or trim
        if len(tokens) < self.max_length:
            tokens = tokens + [0] * (self.max_length - len(tokens))
        else:
            tokens = tokens[:self.max_length]
        
        return torch.LongTensor(tokens)

# ==================== TRAINING ====================
def train_epoch(model, loader, optimizer, device, tokenizer):
    model.train()
    total_loss = 0
    emotion_criterion = nn.CrossEntropyLoss()
    intensity_criterion = nn.MSELoss()
    
    pbar = tqdm(loader, desc="Training")
    for batch in pbar:
        # Tokenize texts
        text_tensors = torch.stack([tokenizer.encode(text) for text in batch['text']]).to(device)
        emotion_labels = torch.LongTensor(batch['emotion']).to(device)
        intensity_labels = torch.tensor(batch['intensity'], dtype=torch.float32).to(device)
        
        optimizer.zero_grad()
        
        emotion_logits, intensity_pred = model(text_tensors)
        
        e_loss = emotion_criterion(emotion_logits, emotion_labels)
        i_loss = intensity_criterion(intensity_pred, intensity_labels)
        loss = e_loss + 0.5 * i_loss
        
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        pbar.set_postfix({'loss': f'{loss.item():.3f}'})
    
    return total_loss / len(loader)

def validate(model, loader, device, tokenizer):
    model.eval()
    all_preds = []
    all_labels = []
    
    with torch.no_grad():
        for batch in tqdm(loader, desc="Validating"):
            text_tensors = torch.stack([tokenizer.encode(text) for text in batch['text']]).to(device)
            emotion_labels = batch['emotion']
            
            emotion_logits, _ = model(text_tensors)
            preds = torch.argmax(emotion_logits, dim=1).cpu().numpy()
            
            all_preds.extend(preds)
            all_labels.extend(emotion_labels)
    
    accuracy = accuracy_score(all_labels, all_preds)
    f1 = f1_score(all_labels, all_preds, average='weighted')
    
    return accuracy, f1

# ==================== MAIN ====================
def main():
    print("=" * 60)
    print("EMOTION DETECTION MODEL - TRAINING")
    print("=" * 60)
    
    device = torch.device(CONFIG['device'])
    print(f"\n✓ Using device: {device}")
    
    # Load dataset from disk
    print("\n📂 Loading emotion dataset...")
    dataset = load_from_disk("emotion_detection/data/raw/ravdess_hf")
    
    print(f"✓ Train samples: {len(dataset['train'])}")
    print(f"✓ Val samples: {len(dataset['validation'])}")
    print(f"✓ Test samples: {len(dataset['test'])}")
    
    # Create datasets
    train_dataset = EmotionDataset(dataset['train'], CONFIG['max_length'])
    val_dataset = EmotionDataset(dataset['validation'], CONFIG['max_length'])
    
    # Build vocabulary
    print("\n📝 Building vocabulary...")
    tokenizer = SimpleTokenizer(max_length=100)
    all_texts = [item['text'] for item in dataset['train']]
    tokenizer.build_vocab(all_texts)
    print(f"✓ Vocabulary size: {tokenizer.vocab_size}")
    
    # Create loaders
    train_loader = DataLoader(train_dataset, batch_size=CONFIG['batch_size'], shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=CONFIG['batch_size'], shuffle=False)
    
    # Create model
    print("\n🤖 Creating model...")
    model = SimpleEmotionModel(vocab_size=tokenizer.vocab_size, num_emotions=CONFIG['num_emotions']).to(device)
    optimizer = optim.AdamW(model.parameters(), lr=CONFIG['learning_rate'])
    
    # Training loop
    print("\n🏋️ Starting training...\n")
    best_f1 = 0
    
    for epoch in range(CONFIG['epochs']):
        print(f"\nEpoch {epoch+1}/{CONFIG['epochs']}")
        print("-" * 60)
        
        train_loss = train_epoch(model, train_loader, optimizer, device, tokenizer)
        accuracy, f1 = validate(model, val_loader, device, tokenizer)
        
        print(f"Train Loss: {train_loss:.4f}")
        print(f"Val Accuracy: {accuracy:.4f}")
        print(f"Val F1 Score: {f1:.4f}")
        
        # Save best model
        if f1 > best_f1:
            best_f1 = f1
            os.makedirs('checkpoints', exist_ok=True)
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'tokenizer_vocab': tokenizer.vocab,
                'vocab_size': tokenizer.vocab_size,
                'accuracy': accuracy,
                'f1_score': f1
            }, 'checkpoints/best_emotion_model.pth')
            print("✓ Saved best model!")
    
    print("\n" + "=" * 60)
    print(f"🎉 Training Complete! Best F1: {best_f1:.4f}")
    print("=" * 60)

if __name__ == "__main__":
    main()