"""
Train model on multiple CHB-MIT patients (Memory Efficient)
"""

import os
import numpy as np
import torch
import gc
from tqdm import tqdm
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, TensorDataset, WeightedRandomSampler

from config import Config
from preprocessing.segment import process_patient
from models.cnn_lstm_attention import CNNLSTMAttention
from training.trainer import train_model
from training.evaluate import evaluate_model
from utils.visualize import plot_results


def process_patient_efficient(patient_dir, config, max_segments=10000):
    """
    Process patient with memory limits
    
    Args:
        patient_dir: Path to patient folder
        config: Config object
        max_segments: Maximum segments to keep per patient (for memory)
    
    Returns:
        X, y as float32 arrays
    """
    X, y = process_patient(patient_dir, config)
    
    # Convert to float32 (half the memory of float64)
    X = X.astype(np.float32)
    
    # If too many segments, sample a balanced subset
    if len(y) > max_segments:
        # Keep all seizure segments
        seizure_idx = np.where(y == 1)[0]
        normal_idx = np.where(y == 0)[0]
        
        # Sample normal segments
        n_normal_to_keep = min(len(normal_idx), max_segments - len(seizure_idx))
        normal_idx_sampled = np.random.choice(normal_idx, n_normal_to_keep, replace=False)
        
        # Combine indices
        keep_idx = np.concatenate([seizure_idx, normal_idx_sampled])
        np.random.shuffle(keep_idx)
        
        X = X[keep_idx]
        y = y[keep_idx]
        
        print(f"   📉 Sampled to {len(y)} segments (kept all {len(seizure_idx)} seizures)")
    
    return X, y


def process_multiple_patients_efficient(patient_ids, config, max_per_patient=10000):
    """
    Process multiple patients with memory efficiency
    """
    all_X = []
    all_y = []
    
    print("=" * 50)
    print("📊 Processing Multiple Patients (Memory Efficient)")
    print("=" * 50)
    
    for patient_id in patient_ids:
        patient_dir = os.path.join(config.DATA_PATH, patient_id)
        
        if not os.path.exists(patient_dir):
            print(f"⚠️ Skipping {patient_id} - folder not found")
            continue
        
        try:
            X, y = process_patient_efficient(patient_dir, config, max_per_patient)
            all_X.append(X)
            all_y.append(y)
            print(f"   {patient_id}: {X.shape[0]} segments, {y.sum()} seizure")
            
            # Force garbage collection
            gc.collect()
            
        except Exception as e:
            print(f"⚠️ Error processing {patient_id}: {e}")
            continue
    
    if len(all_X) == 0:
        raise ValueError("No patients were processed successfully!")
    
    # Find minimum channel count
    min_channels = min(x.shape[1] for x in all_X)
    print(f"\n📏 Standardizing to {min_channels} channels")
    
    # Trim channels and combine one at a time to save memory
    print("📦 Combining datasets...")
    
    # Process first patient
    X_combined = all_X[0][:, :min_channels, :]
    y_combined = all_y[0]
    
    # Add remaining patients one at a time
    for i in range(1, len(all_X)):
        X_combined = np.concatenate([X_combined, all_X[i][:, :min_channels, :]], axis=0)
        y_combined = np.concatenate([y_combined, all_y[i]], axis=0)
        
        # Clear the original to free memory
        all_X[i] = None
        all_y[i] = None
        gc.collect()
    
    # Clear the list
    all_X = None
    all_y = None
    gc.collect()
    
    print(f"\n✅ Combined Dataset:")
    print(f"   Total segments: {X_combined.shape[0]}")
    print(f"   Seizure: {y_combined.sum()} ({100*y_combined.mean():.2f}%)")
    print(f"   Normal: {(1-y_combined).sum()} ({100*(1-y_combined.mean()):.2f}%)")
    print(f"   Shape: {X_combined.shape}")
    print(f"   Memory: {X_combined.nbytes / 1e9:.2f} GB")
    
    return X_combined, y_combined, min_channels


def create_dataloaders_efficient(X, y, config):
    """
    Create dataloaders with memory efficiency
    """
    # Split data
    X_trainval, X_test, y_trainval, y_test = train_test_split(
        X, y,
        test_size=config.TEST_SIZE,
        stratify=y,
        random_state=config.RANDOM_STATE
    )
    
    X_train, X_val, y_train, y_val = train_test_split(
        X_trainval, y_trainval,
        test_size=config.VAL_SIZE,
        stratify=y_trainval,
        random_state=config.RANDOM_STATE
    )
    
    # Free memory
    del X_trainval, y_trainval
    gc.collect()
    
    print(f"\n📊 Data splits:")
    print(f"   Train: {len(y_train)} (seizure: {y_train.sum()})")
    print(f"   Val:   {len(y_val)} (seizure: {y_val.sum()})")
    print(f"   Test:  {len(y_test)} (seizure: {y_test.sum()})")
    
    # Create datasets
    train_dataset = TensorDataset(
        torch.from_numpy(X_train),
        torch.from_numpy(y_train)
    )
    val_dataset = TensorDataset(
        torch.from_numpy(X_val),
        torch.from_numpy(y_val)
    )
    test_dataset = TensorDataset(
        torch.from_numpy(X_test),
        torch.from_numpy(y_test)
    )
    
    # Weighted sampler for class imbalance
    class_counts = np.bincount(y_train.astype(int))
    weights = 1.0 / class_counts
    sample_weights = weights[y_train.astype(int)]
    sampler = WeightedRandomSampler(sample_weights, len(sample_weights))
    
    # Create loaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=config.BATCH_SIZE,
        sampler=sampler,
        pin_memory=True,
        num_workers=0
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=config.BATCH_SIZE,
        shuffle=False,
        pin_memory=True,
        num_workers=0
    )
    test_loader = DataLoader(
        test_dataset,
        batch_size=config.BATCH_SIZE,
        shuffle=False,
        pin_memory=True,
        num_workers=0
    )
    
    return train_loader, val_loader, test_loader


def main():
    print("=" * 50)
    print("🧠 Multi-Patient Seizure Detection Training")
    print("   (Memory Efficient Version)")
    print("=" * 50)
    
    # Config
    config = Config()
    config.DATA_PATH = 'data/chbmit'
    config.BATCH_SIZE = 32
    config.EPOCHS = 30
    config.LEARNING_RATE = 0.0005
    
    # Patients to include
    patient_ids = ['chb01', 'chb02', 'chb03']
    
    # Max segments per patient (adjust based on your RAM)
    # 10000 segments ≈ 1 GB per patient
    max_segments_per_patient = 10000
    
    print(f"\n🖥️ Device: {config.DEVICE}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
    
    print(f"\n👥 Patients: {patient_ids}")
    print(f"📉 Max segments per patient: {max_segments_per_patient}")
    
    # Process all patients
    X, y, n_channels = process_multiple_patients_efficient(
        patient_ids, config, max_segments_per_patient
    )
    
    # Create dataloaders
    train_loader, val_loader, test_loader = create_dataloaders_efficient(X, y, config)
    
    # Free the large arrays
    del X, y
    gc.collect()
    
    # Create model
    n_samples = 1024  # 4 seconds * 256 Hz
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
    print(f"   Input: ({n_channels} channels, {n_samples} samples)")
    print(f"   Params: {sum(p.numel() for p in model.parameters()):,}")
    
    # Train
    model, history = train_model(model, train_loader, val_loader, config)
    
    # Evaluate
    preds, labels, cm = evaluate_model(model, test_loader, config)
    
    # Plot results
    plot_results(history, cm, save_path='results_multi_patient.png')
    
    # Save model
    model_filename = f'seizure_model_multi_{len(patient_ids)}patients.pth'
    torch.save(model.state_dict(), model_filename)
    print(f"💾 Model saved: {model_filename}")
    print(f"📁 Saved to: {os.path.abspath(model_filename)}")
    
    print("\n✅ Training complete!")


if __name__ == "__main__":
    main()