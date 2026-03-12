"""
Train model with guaranteed seizure inclusion from all patients
"""

import os
import numpy as np
import torch
import gc
from tqdm import tqdm
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, TensorDataset, WeightedRandomSampler

from config import Config
from preprocessing.load_data import parse_summary_file, load_edf_file, get_edf_files
from preprocessing.preprocess import preprocess_raw, normalize_data
from preprocessing.segment import segment_data
from models.cnn_lstm_attention import CNNLSTMAttention
from training.trainer import train_model
from training.evaluate import evaluate_model
from utils.visualize import plot_results

import mne
mne.set_log_level('ERROR')


def process_patient_balanced(patient_dir, config, max_normal_segments=5000):
    """
    Process patient with ALL seizure segments and sampled normal segments
    """
    print(f"\n📂 Processing: {patient_dir}")
    
    # Parse annotations
    patient_id = os.path.basename(patient_dir)
    seizure_dict = parse_summary_file(patient_dir)
    edf_files = get_edf_files(patient_dir)
    
    print(f"   Files: {len(edf_files)}")
    
    all_seizure_segments = []
    all_seizure_labels = []
    all_normal_segments = []
    all_normal_labels = []
    n_channels = None
    
    for edf_file in tqdm(edf_files, desc=f"   Loading {patient_id}"):
        filepath = os.path.join(patient_dir, edf_file)
        
        try:
            # Load
            raw = mne.io.read_raw_edf(filepath, preload=True, verbose=False)
            
            # Preprocess
            raw = preprocess_raw(raw, config.SAMPLING_RATE, config.LOW_FREQ, config.HIGH_FREQ)
            
            # Get data and normalize
            data = raw.get_data().astype(np.float32)
            data = normalize_data(data)
            
            # Track channels
            if n_channels is None:
                n_channels = data.shape[0]
            else:
                n_channels = min(n_channels, data.shape[0])
            
            # Get seizure times
            seizure_times = seizure_dict.get(edf_file, [])
            
            # Segment
            segments, labels = segment_data(
                data,
                config.SAMPLING_RATE,
                config.WINDOW_SEC,
                config.OVERLAP,
                seizure_times
            )
            
            # Separate seizure and normal segments
            seizure_mask = labels == 1
            normal_mask = labels == 0
            
            if seizure_mask.sum() > 0:
                all_seizure_segments.append(segments[seizure_mask].astype(np.float32))
                all_seizure_labels.append(labels[seizure_mask])
                print(f"      ✅ {edf_file}: Found {seizure_mask.sum()} seizure segments!")
            
            if normal_mask.sum() > 0:
                all_normal_segments.append(segments[normal_mask].astype(np.float32))
                all_normal_labels.append(labels[normal_mask])
            
        except Exception as e:
            print(f"\n   ⚠️ Error: {edf_file}: {e}")
            continue
    
    # Combine seizure segments (keep ALL of them)
    if len(all_seizure_segments) > 0:
        X_seizure = np.concatenate(all_seizure_segments, axis=0)
        y_seizure = np.concatenate(all_seizure_labels, axis=0)
    else:
        X_seizure = np.array([]).reshape(0, n_channels, config.WINDOW_SEC * config.SAMPLING_RATE)
        y_seizure = np.array([])
    
    # Combine and sample normal segments
    if len(all_normal_segments) > 0:
        X_normal_all = np.concatenate(all_normal_segments, axis=0)
        y_normal_all = np.concatenate(all_normal_labels, axis=0)
        
        # Sample normal segments if too many
        if len(y_normal_all) > max_normal_segments:
            idx = np.random.choice(len(y_normal_all), max_normal_segments, replace=False)
            X_normal = X_normal_all[idx]
            y_normal = y_normal_all[idx]
        else:
            X_normal = X_normal_all
            y_normal = y_normal_all
    else:
        X_normal = np.array([]).reshape(0, n_channels, config.WINDOW_SEC * config.SAMPLING_RATE)
        y_normal = np.array([])
    
    # Combine seizure and normal
    if len(y_seizure) > 0 and len(y_normal) > 0:
        X = np.concatenate([X_seizure, X_normal], axis=0)
        y = np.concatenate([y_seizure, y_normal], axis=0)
    elif len(y_seizure) > 0:
        X, y = X_seizure, y_seizure
    else:
        X, y = X_normal, y_normal
    
    print(f"\n   📊 {patient_id} Summary:")
    print(f"      Seizure segments: {len(y_seizure)} (ALL included)")
    print(f"      Normal segments: {len(y_normal)} (sampled from {len(y_normal_all) if len(all_normal_segments) > 0 else 0})")
    print(f"      Total: {len(y)}")
    
    return X, y, n_channels


def main():
    print("=" * 60)
    print("🧠 Balanced Training - All Seizures Included")
    print("=" * 60)
    
    # Config
    config = Config()
    config.DATA_PATH = 'data/chbmit'
    config.BATCH_SIZE = 32
    config.EPOCHS = 30
    config.LEARNING_RATE = 0.0005
    
    # Patients
    patient_ids = ['chb01', 'chb02', 'chb03']
    
    print(f"\n🖥️ Device: {config.DEVICE}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
    
    print(f"\n👥 Patients: {patient_ids}")
    
    # Process each patient
    all_X = []
    all_y = []
    min_channels = None
    
    for patient_id in patient_ids:
        patient_dir = os.path.join(config.DATA_PATH, patient_id)
        
        if not os.path.exists(patient_dir):
            print(f"⚠️ Skipping {patient_id} - folder not found")
            continue
        
        X, y, n_ch = process_patient_balanced(patient_dir, config, max_normal_segments=5000)
        
        if len(y) > 0:
            all_X.append(X)
            all_y.append(y)
            
            if min_channels is None:
                min_channels = n_ch
            else:
                min_channels = min(min_channels, n_ch)
        
        gc.collect()
    
    # Standardize channels
    print(f"\n📏 Standardizing to {min_channels} channels")
    all_X = [x[:, :min_channels, :] for x in all_X]
    
    # Combine all
    X_combined = np.concatenate(all_X, axis=0)
    y_combined = np.concatenate(all_y, axis=0)
    
    # Shuffle
    shuffle_idx = np.random.permutation(len(y_combined))
    X_combined = X_combined[shuffle_idx]
    y_combined = y_combined[shuffle_idx]
    
    print(f"\n✅ Combined Dataset:")
    print(f"   Total: {len(y_combined)} segments")
    print(f"   Seizure: {y_combined.sum()} ({100*y_combined.mean():.2f}%)")
    print(f"   Normal: {(1-y_combined).sum()} ({100*(1-y_combined.mean()):.2f}%)")
    print(f"   Memory: {X_combined.nbytes / 1e9:.2f} GB")
    
    # Split data
    X_trainval, X_test, y_trainval, y_test = train_test_split(
        X_combined, y_combined,
        test_size=0.2,
        stratify=y_combined,
        random_state=42
    )
    
    X_train, X_val, y_train, y_val = train_test_split(
        X_trainval, y_trainval,
        test_size=0.2,
        stratify=y_trainval,
        random_state=42
    )
    
    del X_trainval, y_trainval, X_combined, y_combined
    gc.collect()
    
    print(f"\n📊 Data splits:")
    print(f"   Train: {len(y_train)} (seizure: {y_train.sum()})")
    print(f"   Val:   {len(y_val)} (seizure: {y_val.sum()})")
    print(f"   Test:  {len(y_test)} (seizure: {y_test.sum()})")
    
    # Create dataloaders
    train_dataset = TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train))
    val_dataset = TensorDataset(torch.from_numpy(X_val), torch.from_numpy(y_val))
    test_dataset = TensorDataset(torch.from_numpy(X_test), torch.from_numpy(y_test))
    
    # Weighted sampler
    class_counts = np.bincount(y_train.astype(int))
    weights = 1.0 / class_counts
    sample_weights = weights[y_train.astype(int)]
    sampler = WeightedRandomSampler(sample_weights, len(sample_weights))
    
    train_loader = DataLoader(train_dataset, batch_size=config.BATCH_SIZE, sampler=sampler, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=config.BATCH_SIZE, shuffle=False, pin_memory=True)
    test_loader = DataLoader(test_dataset, batch_size=config.BATCH_SIZE, shuffle=False, pin_memory=True)
    
    # Create model
    n_samples = X_train.shape[2]
    model = CNNLSTMAttention(
        n_channels=min_channels,
        n_samples=n_samples,
        n_classes=2,
        cnn_filters=[32, 64, 128],
        lstm_hidden=128,
        lstm_layers=2,
        dropout=0.3
    )
    
    print(f"\n🏗️ Model: CNN-LSTM-Attention")
    print(f"   Input: ({min_channels} channels, {n_samples} samples)")
    print(f"   Params: {sum(p.numel() for p in model.parameters()):,}")
    
    # Train
    model, history = train_model(model, train_loader, val_loader, config)
    
    # Evaluate
    preds, labels, cm = evaluate_model(model, test_loader, config)
    
    # Plot
    plot_results(history, cm, save_path='results_balanced.png')
    
    # Save
    model_path = 'seizure_model_balanced.pth'
    torch.save(model.state_dict(), model_path)
    print(f"💾 Model saved: {model_path}")
    print(f"📁 Full path: {os.path.abspath(model_path)}")
    
    print("\n✅ Training complete!")


if __name__ == "__main__":
    main()