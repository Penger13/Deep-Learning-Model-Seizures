"""
Debug: Compare training data vs test-time data
"""

import os
import numpy as np
import mne
from config import Config

# Training imports
from preprocessing.preprocess import preprocess_raw, normalize_data
from preprocessing.segment import segment_data
from preprocessing.load_data import parse_summary_file

# Test-time imports
from api.eeg_processor import EEGProcessor
from api.predictor import SeizurePredictor

mne.set_log_level('ERROR')


def get_training_segment(filepath, seizure_start, config):
    """Get a segment the way training does it"""
    raw = mne.io.read_raw_edf(filepath, preload=True, verbose=False)
    raw = preprocess_raw(raw, config.SAMPLING_RATE, config.LOW_FREQ, config.HIGH_FREQ)
    
    data = raw.get_data().astype(np.float32)
    data = normalize_data(data)
    
    # Get window at seizure start
    start_sample = int(seizure_start * config.SAMPLING_RATE)
    end_sample = start_sample + int(config.WINDOW_SEC * config.SAMPLING_RATE)
    
    segment = data[:, start_sample:end_sample]
    return segment, raw.ch_names


def get_test_segment(filepath, seizure_start, processor):
    """Get a segment the way eeg_processor does it"""
    info = processor.load_edf(filepath)
    raw = processor.preprocess(info['raw'])
    
    window = processor.get_window(raw, seizure_start)
    return window['data'], window['channels']


def compare_segments(seg1, seg2, name1, name2):
    """Compare two segments"""
    print(f"\n   Comparing {name1} vs {name2}:")
    print(f"      Shape 1: {seg1.shape}, Shape 2: {seg2.shape}")
    
    # Truncate to same size
    min_ch = min(seg1.shape[0], seg2.shape[0])
    min_samp = min(seg1.shape[1], seg2.shape[1])
    
    s1 = seg1[:min_ch, :min_samp]
    s2 = seg2[:min_ch, :min_samp]
    
    # Compare statistics
    print(f"      Segment 1 - mean: {s1.mean():.4f}, std: {s1.std():.4f}")
    print(f"      Segment 2 - mean: {s2.mean():.4f}, std: {s2.std():.4f}")
    
    # Correlation
    corr = np.corrcoef(s1.flatten(), s2.flatten())[0, 1]
    print(f"      Correlation: {corr:.4f}")
    
    # Max difference
    diff = np.abs(s1 - s2)
    print(f"      Max difference: {diff.max():.4f}")
    print(f"      Mean difference: {diff.mean():.4f}")
    
    return corr


def main():
    config = Config()
    processor = EEGProcessor()
    predictor = SeizurePredictor(model_path='seizure_model_balanced.pth')
    
    print("=" * 60)
    print("🔍 Comparing Training vs Test-Time Data Processing")
    print("=" * 60)
    
    # Test cases
    test_cases = [
        ('chb01', 'chb01_21.edf', 327),  # Doesn't work
        ('chb02', 'chb02_16.edf', 130),   # Works
        ('chb03', 'chb03_01.edf', 362),   # Doesn't work
    ]
    
    for patient, filename, seizure_time in test_cases:
        filepath = os.path.join('data', 'chbmit', patient, filename)
        
        print(f"\n{'='*60}")
        print(f"📄 {filename} - Seizure at {seizure_time}s")
        print(f"{'='*60}")
        
        # Get segments both ways
        train_seg, train_ch = get_training_segment(filepath, seizure_time, config)
        test_seg, test_ch = get_test_segment(filepath, seizure_time, processor)
        
        print(f"\n   Training channels ({len(train_ch)}): {train_ch[:5]}...")
        print(f"   Test channels ({len(test_ch)}): {test_ch[:5]}...")
        
        # Check if channels match
        if train_ch[:23] == test_ch[:23]:
            print(f"   ✅ Channels match!")
        else:
            print(f"   ❌ Channels DIFFERENT!")
            for i, (tc, tec) in enumerate(zip(train_ch[:10], test_ch[:10])):
                match = "✅" if tc == tec else "❌"
                print(f"      {i}: {tc} vs {tec} {match}")
        
        # Compare the actual data
        corr = compare_segments(train_seg, test_seg, "Training", "Test")
        
        # Now run predictions on BOTH segments
        print(f"\n   🧠 Predictions:")
        
        # Training segment
        train_pred = predictor.predict(train_seg[:23, :1024], return_attention=False)
        print(f"      Training segment: {train_pred['prediction']} "
              f"(seizure_prob: {train_pred['probabilities']['seizure']*100:.1f}%)")
        
        # Test segment
        test_pred = predictor.predict(test_seg[:23, :1024], return_attention=False)
        print(f"      Test segment: {test_pred['prediction']} "
              f"(seizure_prob: {test_pred['probabilities']['seizure']*100:.1f}%)")


if __name__ == "__main__":
    main()