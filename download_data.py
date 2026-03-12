"""
Download CHB-MIT dataset - Multiple Patients
"""

import os
import urllib.request
from tqdm import tqdm


def get_patient_files(patient_id):
    """
    Get list of files for each patient
    Note: This includes key files with seizures marked with *
    """
    patient_files = {
        'chb01': [
            'chb01-summary.txt',
            'chb01_01.edf', 'chb01_02.edf', 'chb01_03.edf*', 'chb01_04.edf*',
            'chb01_05.edf', 'chb01_06.edf', 'chb01_07.edf', 'chb01_08.edf',
            'chb01_09.edf', 'chb01_10.edf', 'chb01_11.edf', 'chb01_12.edf',
            'chb01_13.edf', 'chb01_14.edf', 'chb01_15.edf*', 'chb01_16.edf*',
            'chb01_17.edf', 'chb01_18.edf*', 'chb01_19.edf', 'chb01_20.edf',
            'chb01_21.edf*', 'chb01_22.edf', 'chb01_23.edf', 'chb01_24.edf',
            'chb01_25.edf', 'chb01_26.edf*', 'chb01_27.edf', 'chb01_28.edf',
            'chb01_29.edf', 'chb01_30.edf', 'chb01_31.edf', 'chb01_32.edf',
            'chb01_33.edf', 'chb01_34.edf', 'chb01_35.edf', 'chb01_36.edf',
            'chb01_37.edf', 'chb01_38.edf', 'chb01_39.edf', 'chb01_40.edf',
            'chb01_41.edf', 'chb01_42.edf', 'chb01_43.edf', 'chb01_46.edf',
        ],
        'chb02': [
            'chb02-summary.txt',
            'chb02_01.edf', 'chb02_02.edf', 'chb02_03.edf', 'chb02_04.edf',
            'chb02_05.edf', 'chb02_06.edf', 'chb02_07.edf', 'chb02_08.edf',
            'chb02_09.edf', 'chb02_10.edf', 'chb02_11.edf', 'chb02_12.edf',
            'chb02_13.edf', 'chb02_14.edf', 'chb02_15.edf', 'chb02_16.edf*',
            'chb02_16+.edf*', 'chb02_17.edf', 'chb02_18.edf', 'chb02_19.edf*',
        ],
        'chb03': [
            'chb03-summary.txt',
            'chb03_01.edf*', 'chb03_02.edf*', 'chb03_03.edf', 'chb03_04.edf*',
            'chb03_05.edf', 'chb03_06.edf', 'chb03_07.edf', 'chb03_08.edf',
            'chb03_09.edf', 'chb03_10.edf', 'chb03_11.edf', 'chb03_12.edf',
            'chb03_13.edf', 'chb03_14.edf', 'chb03_15.edf', 'chb03_16.edf',
            'chb03_17.edf', 'chb03_18.edf', 'chb03_19.edf', 'chb03_20.edf',
            'chb03_21.edf', 'chb03_22.edf', 'chb03_23.edf', 'chb03_24.edf',
            'chb03_25.edf', 'chb03_26.edf', 'chb03_27.edf', 'chb03_28.edf',
            'chb03_29.edf', 'chb03_30.edf', 'chb03_31.edf', 'chb03_32.edf',
            'chb03_33.edf', 'chb03_34.edf*', 'chb03_35.edf', 'chb03_36.edf*',
            'chb03_37.edf', 'chb03_38.edf',
        ],
        'chb04': [
            'chb04-summary.txt',
            'chb04_01.edf', 'chb04_02.edf', 'chb04_03.edf', 'chb04_04.edf',
            'chb04_05.edf*', 'chb04_06.edf', 'chb04_07.edf', 'chb04_08.edf*',
            'chb04_09.edf', 'chb04_10.edf', 'chb04_11.edf', 'chb04_12.edf',
            'chb04_13.edf', 'chb04_14.edf', 'chb04_15.edf', 'chb04_16.edf',
            'chb04_17.edf', 'chb04_18.edf', 'chb04_19.edf', 'chb04_20.edf',
            'chb04_21.edf', 'chb04_22.edf', 'chb04_23.edf', 'chb04_24.edf',
            'chb04_25.edf', 'chb04_26.edf', 'chb04_27.edf', 'chb04_28.edf*',
            'chb04_29.edf', 'chb04_30.edf', 'chb04_31.edf', 'chb04_32.edf',
            'chb04_33.edf', 'chb04_34.edf', 'chb04_35.edf', 'chb04_36.edf',
            'chb04_37.edf', 'chb04_38.edf', 'chb04_39.edf', 'chb04_40.edf',
            'chb04_41.edf', 'chb04_42.edf', 'chb04_43.edf',
        ],
        'chb05': [
            'chb05-summary.txt',
            'chb05_01.edf', 'chb05_02.edf', 'chb05_03.edf', 'chb05_04.edf',
            'chb05_05.edf', 'chb05_06.edf*', 'chb05_07.edf', 'chb05_08.edf',
            'chb05_09.edf', 'chb05_10.edf', 'chb05_11.edf', 'chb05_12.edf',
            'chb05_13.edf*', 'chb05_14.edf', 'chb05_15.edf', 'chb05_16.edf*',
            'chb05_17.edf*', 'chb05_18.edf', 'chb05_19.edf', 'chb05_20.edf',
            'chb05_21.edf', 'chb05_22.edf*', 'chb05_23.edf', 'chb05_24.edf',
            'chb05_25.edf', 'chb05_26.edf', 'chb05_27.edf', 'chb05_28.edf',
            'chb05_29.edf', 'chb05_30.edf', 'chb05_31.edf', 'chb05_32.edf',
            'chb05_33.edf', 'chb05_34.edf', 'chb05_35.edf', 'chb05_36.edf',
            'chb05_37.edf', 'chb05_38.edf', 'chb05_39.edf',
        ],
    }
    
    # Remove asterisks (seizure markers) from filenames
    if patient_id in patient_files:
        return [f.replace('*', '') for f in patient_files[patient_id]]
    return []


def download_patient(patient_id, output_base='data/chbmit'):
    """
    Download all files for a single patient
    """
    output_dir = os.path.join(output_base, patient_id)
    os.makedirs(output_dir, exist_ok=True)
    
    base_url = f"https://physionet.org/files/chbmit/1.0.0/{patient_id}/"
    files = get_patient_files(patient_id)
    
    if not files:
        print(f"❌ No file list for {patient_id}")
        return False
    
    print(f"\n📥 Downloading {patient_id} ({len(files)} files)...")
    
    downloaded = 0
    skipped = 0
    failed = 0
    
    for filename in tqdm(files, desc=f"   {patient_id}"):
        url = base_url + filename
        output_path = os.path.join(output_dir, filename)
        
        # Skip if already exists
        if os.path.exists(output_path):
            skipped += 1
            continue
        
        try:
            urllib.request.urlretrieve(url, output_path)
            downloaded += 1
        except Exception as e:
            print(f"\n   ⚠️ Failed: {filename} - {e}")
            failed += 1
    
    print(f"   ✅ Downloaded: {downloaded}, Skipped: {skipped}, Failed: {failed}")
    return True


def download_multiple_patients(patient_ids):
    """
    Download multiple patients
    """
    print("=" * 50)
    print("📥 CHB-MIT Dataset Downloader")
    print("=" * 50)
    
    for patient_id in patient_ids:
        download_patient(patient_id)
    
    print("\n" + "=" * 50)
    print("✅ Download complete!")
    print("=" * 50)


if __name__ == "__main__":
    # Download just 2 new patients (you already have chb01)
    patients_to_download = ['chb02', 'chb03']
    
    download_multiple_patients(patients_to_download)