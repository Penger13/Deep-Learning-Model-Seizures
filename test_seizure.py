"""
Test seizure detection on known seizure times
"""

import os
import numpy as np
from api.predictor import SeizurePredictor
from api.eeg_processor import EEGProcessor

def test_seizure_detection():
    # Initialize
    predictor = SeizurePredictor(model_path='seizure_model_balanced.pth')
    processor = EEGProcessor()
    
    # Test cases: (patient, file, seizure_start, seizure_end)
    test_cases = [
        ('chb01', 'chb01_21.edf', 327, 420),
        ('chb01', 'chb01_04.edf', 1467, 1494),
        ('chb03', 'chb03_01.edf', 362, 414),
        ('chb02', 'chb02_16.edf', 130, 212),
    ]
    
    print("=" * 60)
    print("🧪 Testing Seizure Detection on Known Seizure Times")
    print("=" * 60)
    
    for patient, filename, sz_start, sz_end in test_cases:
        patient_dir = os.path.join('data', 'chbmit', patient)
        filepath = os.path.join(patient_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"\n❌ File not found: {filepath}")
            continue
        
        print(f"\n📂 Testing: {filename}")
        print(f"   Known seizure: {sz_start}s - {sz_end}s")
        
        try:
            # Load and preprocess
            info = processor.load_edf(filepath)
            raw = processor.preprocess(info['raw'])
            
            # Test at different times within the seizure
            test_times = [
                sz_start - 10,      # Before seizure
                sz_start,           # Seizure start
                sz_start + 10,      # During seizure
                (sz_start + sz_end) // 2,  # Middle of seizure
                sz_end - 10,        # Near end of seizure
            ]
            
            print(f"   Testing windows:")
            
            for t in test_times:
                if t < 0 or t + 4 > info['duration']:
                    continue
                    
                window = processor.get_window(raw, t)
                result = predictor.predict(window['data'], return_attention=False)
                
                status = "🚨 SEIZURE" if result['prediction'] == 'seizure' else "✅ Normal"
                conf = result['confidence'] * 100
                sz_prob = result['probabilities']['seizure'] * 100
                
                in_seizure = "📍 IN SEIZURE" if sz_start <= t <= sz_end else ""
                
                print(f"      {t:6.1f}s: {status} (conf: {conf:.1f}%, seizure_prob: {sz_prob:.1f}%) {in_seizure}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Testing complete!")
    print("=" * 60)


if __name__ == "__main__":
    test_seizure_detection()