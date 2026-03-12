"""
Main entry point for seizure detection pipeline
"""

import torch

from config import Config
from preprocessing import process_patient
from models import SimpleCNN
from training import create_dataloaders, train_model, evaluate_model
from utils import plot_results


def main():
    print("=" * 50)
    print("🧠 Seizure Detection Pipeline")
    print("=" * 50)
    
    config = Config()
    
    # Check device
    print(f"\n🖥️ Device: {config.DEVICE}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
    
    # Step 1: Process data
    X, y = process_patient(config.DATA_PATH, config)
    
    # Step 2: Create dataloaders
    train_loader, val_loader, test_loader = create_dataloaders(X, y, config)
    
    # Step 3: Create model
    n_channels = X.shape[1]
    n_samples = X.shape[2]
    model = SimpleCNN(n_channels, n_samples)
    
    print(f"\n🏗️ Model: SimpleCNN")
    print(f"   Input: ({n_channels} ch, {n_samples} samples)")
    print(f"   Params: {sum(p.numel() for p in model.parameters()):,}")
    
    # Step 4: Train
    model, history = train_model(model, train_loader, val_loader, config)
    
    # Step 5: Evaluate
    preds, labels, cm = evaluate_model(model, test_loader, config)
    
    # Step 6: Visualize
    plot_results(history, cm)
    
    # Step 7: Save model
    torch.save(model.state_dict(), config.MODEL_SAVE_PATH)
    print(f"💾 Model saved: {config.MODEL_SAVE_PATH}")
    
    print("\n✅ Done!")


if __name__ == "__main__":
    main()