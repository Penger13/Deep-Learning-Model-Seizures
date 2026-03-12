"""
Debug: Check actual seizure segments extracted during preprocessing
"""

import os
import numpy as np
import mne
from preprocessing.load_data import parse_summary_file, get_edf_files
from preprocessing.preprocess import preprocess_raw, normalize_data
from preprocessing.segment import segment_data
from config import Config

mne.set_log_level('ERROR')


def check_seizure_extraction(patient_dir, config):
    """Check if seizure segments are being extracted correctly"""
    patient_id = os.path.basename(patient_dir)
    print(f"\n{'='*60}")
    print(f"📂 Patient: {patient_id}")
    print(f"{'='*60}")
    
    seizure_dict = parse_summary_file(patient_dir)
    edf_files = get_edf_files(patient_dir)
    
    total_seizure_segments = 0
    total_normal_segments = 0
    
    # Only check files with seizures
    for filename, seizure_times in seizure_dict.items():
        if not seizure_times:
            continue
            
        filepath = os.path.join(patient_dir, filename)
        if not os.path.exists(filepath):
            continue
        
        print(f"\n   📄 {filename}")
        print(f"      Documented seizures: {seizure_times}")
        
        try:
            # Load and preprocess (same as training)
            raw = mne.io.read_raw_edf(filepath, preload=True, verbose=False)
            raw = preprocess_raw(raw, config.SAMPLING_RATE, config.LOW_FREQ, config.HIGH_FREQ)
            
            data = raw.get_data().astype(np.float32)
            data = normalize_data(data)
            
            # Segment (same as training)
            segments, labels = segment_data(
                data,
                config.SAMPLING_RATE,
                config.WINDOW_SEC,
                config.OVERLAP,
                seizure_times
            )
            
            n_seizure = labels.sum()
            n_normal = len(labels) - n_seizure
            
            total_seizure_segments += n_seizure
            total_normal_segments += n_normal
            
            print(f"      Total segments: {len(labels)}")
            print(f"      Seizure segments: {n_seizure} {'✅' if n_seizure > 0 else '❌ NONE!'}")
            print(f"      Normal segments: {n_normal}")
            
            # Show which time ranges are labeled as seizure
            if n_seizure > 0:
                seizure_indices = np.where(labels == 1)[0]
                first_idx = seizure_indices[0]
                last_idx = seizure_indices[-1]
                
                first_time = first_idx * config.WINDOW_SEC * (1 - config.OVERLAP)
                last_time = last_idx * config.WINDOW_SEC * (1 - config.OVERLAP)
                
                print(f"      Seizure segment times: {first_time:.1f}s - {last_time:.1f}s")
            else:
                # Debug why no seizure segments
                print(f"      ⚠️ Debugging why no seizure segments...")
                print(f"      Recording duration: {raw.times[-1]:.1f}s")
                print(f"      Seizure times from annotation: {seizure_times}")
                
                # Check if seizure time is within recording
                for sz_start, sz_end in seizure_times:
                    if sz_start > raw.times[-1]:
                        print(f"      ❌ Seizure start {sz_start}s is AFTER recording ends!")
                    elif sz_end < 0:
                        print(f"      ❌ Seizure end {sz_end}s is negative!")
                    else:
                        print(f"      Seizure {sz_start}-{sz_end}s is within recording")
                        
        except Exception as e:
            print(f"      ❌ Error: {e}")
    
    print(f"\n   📊 {patient_id} TOTAL:")
    print(f"      Seizure segments: {total_seizure_segments}")
    print(f"      Normal segments: {total_normal_segments}")
    
    return total_seizure_segments, total_normal_segments


def main():
    config = Config()
    patients = ['chb01', 'chb02', 'chb03']
    base_path = 'data/chbmit'
    
    print("=" * 60)
    print("🔍 Debugging Seizure Segment Extraction")
    print("=" * 60)
    print(f"Window size: {config.WINDOW_SEC}s")
    print(f"Overlap: {config.OVERLAP}")
    print(f"Sampling rate: {config.SAMPLING_RATE} Hz")
    
    grand_total_seizure = 0
    grand_total_normal = 0
    
    for patient_id in patients:
        patient_dir = os.path.join(base_path, patient_id)
        if os.path.exists(patient_dir):
            sz, norm = check_seizure_extraction(patient_dir, config)
            grand_total_seizure += sz
            grand_total_normal += norm
    
    print(f"\n{'='*60}")
    print(f"📋 GRAND TOTAL ACROSS ALL PATIENTS")
    print(f"{'='*60}")
    print(f"   Total seizure segments: {grand_total_seizure}")
    print(f"   Total normal segments: {grand_total_normal}")
    print(f"   Seizure ratio: {100*grand_total_seizure/(grand_total_seizure+grand_total_normal):.2f}%")


if __name__ == "__main__":
    main()