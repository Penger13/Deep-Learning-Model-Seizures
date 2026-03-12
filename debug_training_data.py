"""
Debug: Check what seizure data was actually included in training
"""

import os
import numpy as np
import mne
from preprocessing.load_data import parse_summary_file, get_edf_files

mne.set_log_level('ERROR')

def check_patient_seizures(patient_dir):
    """Check which files have seizures and if they exist"""
    patient_id = os.path.basename(patient_dir)
    print(f"\n{'='*50}")
    print(f"📂 Patient: {patient_id}")
    print(f"{'='*50}")
    
    # Get seizure annotations
    seizure_dict = parse_summary_file(patient_dir)
    edf_files = get_edf_files(patient_dir)
    
    print(f"\n📄 EDF files found: {len(edf_files)}")
    print(f"📋 Files in summary: {len(seizure_dict)}")
    
    seizure_files = []
    for filename, seizures in seizure_dict.items():
        if seizures:
            filepath = os.path.join(patient_dir, filename)
            exists = os.path.exists(filepath)
            status = "✅ EXISTS" if exists else "❌ MISSING"
            print(f"\n   🚨 {filename}: {len(seizures)} seizure(s) - {status}")
            for i, (start, end) in enumerate(seizures):
                print(f"      Seizure {i+1}: {start}s - {end}s (duration: {end-start}s)")
            if exists:
                seizure_files.append((filename, seizures))
    
    return seizure_files


def check_channel_consistency(patient_dir, seizure_files):
    """Check if channels are consistent across seizure files"""
    print(f"\n📊 Channel Consistency Check:")
    
    channel_sets = []
    for filename, _ in seizure_files[:3]:  # Check first 3
        filepath = os.path.join(patient_dir, filename)
        try:
            raw = mne.io.read_raw_edf(filepath, preload=False, verbose=False)
            channels = raw.ch_names
            channel_sets.append((filename, channels))
            print(f"\n   {filename}: {len(channels)} channels")
            print(f"      First 5: {channels[:5]}")
        except Exception as e:
            print(f"   {filename}: Error - {e}")
    
    # Check if all same
    if len(channel_sets) > 1:
        first_channels = set(channel_sets[0][1])
        all_same = all(set(ch) == first_channels for _, ch in channel_sets)
        print(f"\n   All channels same? {'✅ Yes' if all_same else '❌ No'}")


def main():
    patients = ['chb01', 'chb02', 'chb03']
    base_path = 'data/chbmit'
    
    print("=" * 60)
    print("🔍 Debugging Training Data - Seizure File Check")
    print("=" * 60)
    
    all_seizure_files = []
    
    for patient_id in patients:
        patient_dir = os.path.join(base_path, patient_id)
        if os.path.exists(patient_dir):
            seizure_files = check_patient_seizures(patient_dir)
            all_seizure_files.extend([(patient_id, f, s) for f, s in seizure_files])
            check_channel_consistency(patient_dir, seizure_files)
    
    print(f"\n{'='*60}")
    print(f"📋 SUMMARY: Total seizure files across all patients")
    print(f"{'='*60}")
    
    for patient_id, filename, seizures in all_seizure_files:
        print(f"   {patient_id}/{filename}: {len(seizures)} seizure(s)")
    
    print(f"\n   Total files with seizures: {len(all_seizure_files)}")


if __name__ == "__main__":
    main()