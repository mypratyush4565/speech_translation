from datasets import load_dataset
import os

print("Downloading emotion speech dataset...")

# Alternative: Use CREMA-D or combined dataset
try:
    dataset = load_dataset("Aniemore/ravdess")
    dataset.save_to_disk("./ravdess_hf")
    print(f"✓ Dataset downloaded! Samples: {len(dataset['train'])}")
except:
    print("Trying alternative dataset...")
    dataset = load_dataset("emotion", "split")
    dataset.save_to_disk("./ravdess_hf")
    print(f"✓ Dataset downloaded! Samples: {len(dataset['train'])}")
