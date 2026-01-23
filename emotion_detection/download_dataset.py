from datasets import load_dataset
import os

print("Downloading RAVDESS dataset...")

# Use the working dataset repository
dataset = load_dataset("padmalcom/ravdess-emotional-speech")

# Save to disk
dataset.save_to_disk("./ravdess_hf")
print(f"✓ Dataset downloaded successfully!")
print(f"✓ Total samples: {len(dataset['train'])}")
