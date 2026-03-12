"""
Test CHB-MIT trained model on TUH dataset
Cross-dataset generalization evaluation
"""

import os
import sys
import numpy as np
from tqdm import tqdm

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api.tuh_processor import TUHProcessor, get_tuh_patients_with_seizures
from api.predictor import SeizurePredictor


def test_tuh_seizure_detection(tuh_dir, model_path='seizure_model_balanced.pth'):
    """
    Test seizure detection on TUH dataset
    
    Args:
        tuh_dir: Path to TUH data directory
        model_path: Path to trained model
    """
    print("=" * 70)
    print("🧪 Cross-Dataset Evaluation: CHB-MIT Model → TUH Data")
    print("=" * 70)
    
    # Initialize
    processor = TUHProcessor()
    predictor = SeizurePredictor(model_path=model_path)
    
    # Find all TUH files
    print(f"\n📂 Scanning TUH directory: {tuh_dir}")
    patient_summary = get_tuh_patients_with_seizures(tuh_dir)
    
    if not patient_summary:
        print("❌ No TUH files found!")
        print("   Make sure you've downloaded TUH data to:", tuh_dir)
        return
    
    print(f"   Found {len(patient_summary)} patients")
    
    # Summary stats
    total_seizures_annotated = 0
    total_seizures_detected = 0
    total_false_positives = 0
    total_windows_tested = 0
    
    all_results = []
    
    # Process each patient
    for patient_id, patient_data in patient_summary.items():
        print(f"\n{'='*70}")
        print(f"👤 Patient: {patient_id}")
        print(f"   Files: {len(patient_data['files'])}")
        print(f"   Annotated seizures: {patient_data['total_seizures']}")
        print("=" * 70)
        
        if patient_data['total_seizures'] == 0:
            print("   ⚠️ No seizures annotated, skipping...")
            continue
        
        patient_results = {
            'patient_id': patient_id,
            'files': [],
            'seizures_annotated': 0,
            'seizures_detected': 0,
            'false_positives': 0,
            'windows_tested': 0
        }
        
        # Process each file
        for file_info in patient_data['files']:
            seizure_times = file_info['seizures']
            
            if not seizure_times:
                continue
            
            print(f"\n   📄 {file_info['filename']}")
            print(f"      Seizures: {seizure_times}")
            
            try:
                # Load and preprocess
                info = processor.load_and_preprocess(file_info['edf'])
                print(f"      Duration: {info['duration']:.1f}s, Channels: {info['n_channels']}")
                
                file_results = {
                    'filename': file_info['filename'],
                    'seizure_times': seizure_times,
                    'detections': [],
                    'predictions': []
                }
                
                # Test at seizure times
                print(f"\n      🔍 Testing at seizure times:")
                
                for sz_start, sz_end in seizure_times:
                    patient_results['seizures_annotated'] += 1
                    total_seizures_annotated += 1
                    
                    # Test multiple points within seizure
                    test_times = [
                        sz_start,
                        sz_start + (sz_end - sz_start) * 0.25,
                        sz_start + (sz_end - sz_start) * 0.5,
                        sz_start + (sz_end - sz_start) * 0.75,
                    ]
                    
                    seizure_detected = False
                    
                    for t in test_times:
                        if t + processor.window_sec > info['duration']:
                            continue
                        
                        window = processor.get_window(t)
                        result = predictor.predict(window, return_attention=False)
                        
                        patient_results['windows_tested'] += 1
                        total_windows_tested += 1
                        
                        prob = result['probabilities']['seizure'] * 100
                        is_seizure = result['prediction'] == 'seizure'
                        
                        status = "🚨 SEIZURE" if is_seizure else "✅ Normal"
                        print(f"         {t:7.1f}s: {status} (prob: {prob:5.1f}%)")
                        
                        file_results['predictions'].append({
                            'time': t,
                            'prediction': result['prediction'],
                            'probability': prob,
                            'ground_truth': 'seizure'
                        })
                        
                        if is_seizure:
                            seizure_detected = True
                    
                    if seizure_detected:
                        patient_results['seizures_detected'] += 1
                        total_seizures_detected += 1
                        file_results['detections'].append((sz_start, sz_end))
                        print(f"         ✅ Seizure {sz_start:.1f}-{sz_end:.1f}s DETECTED")
                    else:
                        print(f"         ❌ Seizure {sz_start:.1f}-{sz_end:.1f}s MISSED")
                
                # Test some normal segments (before first seizure)
                print(f"\n      🔍 Testing normal segments:")
                
                first_seizure_start = min([s[0] for s in seizure_times])
                normal_test_times = [10, 30, 60]  # Early in recording
                
                for t in normal_test_times:
                    if t + processor.window_sec >= first_seizure_start:
                        continue
                    if t + processor.window_sec > info['duration']:
                        continue
                    
                    window = processor.get_window(t)
                    result = predictor.predict(window, return_attention=False)
                    
                    patient_results['windows_tested'] += 1
                    total_windows_tested += 1
                    
                    prob = result['probabilities']['seizure'] * 100
                    is_seizure = result['prediction'] == 'seizure'
                    
                    status = "🚨 SEIZURE" if is_seizure else "✅ Normal"
                    print(f"         {t:7.1f}s: {status} (prob: {prob:5.1f}%)")
                    
                    file_results['predictions'].append({
                        'time': t,
                        'prediction': result['prediction'],
                        'probability': prob,
                        'ground_truth': 'normal'
                    })
                    
                    if is_seizure:
                        patient_results['false_positives'] += 1
                        total_false_positives += 1
                
                patient_results['files'].append(file_results)
                
            except Exception as e:
                print(f"      ❌ Error processing file: {e}")
                continue
        
        # Patient summary
        if patient_results['seizures_annotated'] > 0:
            recall = patient_results['seizures_detected'] / patient_results['seizures_annotated'] * 100
        else:
            recall = 0
            
        print(f"\n   📊 Patient {patient_id} Summary:")
        print(f"      Seizures detected: {patient_results['seizures_detected']}/{patient_results['seizures_annotated']} ({recall:.1f}%)")
        print(f"      False positives: {patient_results['false_positives']}")
        
        all_results.append(patient_results)
    
    # Final summary
    print("\n" + "=" * 70)
    print("📊 CROSS-DATASET EVALUATION SUMMARY")
    print("=" * 70)
    
    print(f"\n   Model: {model_path}")
    print(f"   Training data: CHB-MIT (chb01, chb02, chb03)")
    print(f"   Test data: TUH EEG Seizure Corpus")
    
    print(f"\n   📈 Results:")
    print(f"      Patients tested: {len(all_results)}")
    print(f"      Total windows tested: {total_windows_tested}")
    print(f"      Seizures annotated: {total_seizures_annotated}")
    print(f"      Seizures detected: {total_seizures_detected}")
    
    if total_seizures_annotated > 0:
        sensitivity = total_seizures_detected / total_seizures_annotated * 100
        print(f"      Sensitivity (Recall): {sensitivity:.1f}%")
    
    print(f"      False positives: {total_false_positives}")
    
    # Performance assessment
    print(f"\n   🎯 Assessment:")
    if total_seizures_annotated > 0:
        sensitivity = total_seizures_detected / total_seizures_annotated * 100
        if sensitivity >= 80:
            print("      ✅ Good cross-dataset generalization!")
        elif sensitivity >= 50:
            print("      ⚠️ Moderate generalization - domain shift effects visible")
        else:
            print("      ❌ Poor generalization - significant domain shift")
    
    print("\n" + "=" * 70)
    print("✅ Cross-dataset evaluation complete!")
    print("=" * 70)
    
    return all_results


def main():
    tuh_dir = "data/tuh"
    
    # Check if TUH data exists
    if not os.path.exists(tuh_dir):
        print("❌ TUH data directory not found!")
        print(f"   Expected: {os.path.abspath(tuh_dir)}")
        print("\n   To download TUH data:")
        print("   1. Register at: https://isip.piconepress.com/projects/tuh_eeg/")
        print("   2. Run: python download_tuh.py")
        return
    
    # Run test
    results = test_tuh_seizure_detection(
        tuh_dir=tuh_dir,
        model_path='seizure_model_balanced.pth'
    )


if __name__ == "__main__":
    main()