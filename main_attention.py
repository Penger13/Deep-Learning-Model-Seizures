"""
Train CNN-LSTM with Attention model
"""

import torch

from config import Config
from preprocessing import process_patient
from models import CNNLSTMAttention
from training import create_dataloaders, train_model, evaluate_model
from utils import plot_results


def main():
    print("=" * 50)
    print("🧠 Seizure Detection - CNN-LSTM-Attention")
    print("=" * 50)
    
    config = Config()
    
    # Adjust for larger model
    config.BATCH_SIZE = 32
    config.EPOCHS = 30
    config.LEARNING_RATE = 0.0005  # Slightly lower for complex model
    
    # Check device
    print(f"\n🖥️ Device: {config.DEVICE}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
    
    # Step 1: Process data
    X, y = process_patient(config.DATA_PATH, config)
    
    # Step 2: Create dataloaders
    train_loader, val_loader, test_loader = create_dataloaders(X, y, config)
    
    # Step 3: Create CNN-LSTM-Attention model
    n_channels = X.shape[1]
    n_samples = X.shape[2]
    
    model = CNNLSTMAttention(
        n_channels=n_channels,
        n_samples=n_samples,
        n_classes=2,
        cnn_filters=[32, 64, 128],
        lstm_hidden=128,
        lstm_layers=2,
        dropout=0.3
    )
    
    print(f"\n🏗️ Model: CNN-LSTM-Attention")
    print(f"   Input: ({n_channels} ch, {n_samples} samples)")
    print(f"   CNN filters: [32, 64, 128]")
    print(f"   LSTM hidden: 128 (bidirectional)")
    print(f"   Attention: Custom attention layer")
    print(f"   Params: {sum(p.numel() for p in model.parameters()):,}")
    
    # Step 4: Train
    model, history = train_model(model, train_loader, val_loader, config)
    
    # Step 5: Evaluate
    preds, labels, cm = evaluate_model(model, test_loader, config)
    
    # Step 6: Visualize
    plot_results(history, cm, save_path='results_attention.png')
    
    # Step 7: Save model
    torch.save(model.state_dict(), 'seizure_model_attention.pth')
    print(f"💾 Model saved: seizure_model_attention.pth")
    
    print("\n✅ Done!")


if __name__ == "__main__":
    main()