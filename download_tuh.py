"""
Download specific TUH patients for cross-dataset testing
Requires TUH credentials from: https://isip.piconepress.com/projects/tuh_eeg/
"""

import os
import subprocess
import getpass

def download_tuh_subset():
    print("=" * 60)
    print("📥 TUH EEG Seizure Corpus - Subset Download")
    print("=" * 60)
    
    # Get credentials
    print("\n🔐 Enter your TUH credentials:")
    username = input("Username: ")
    password = getpass.getpass("Password: ")
    
    # TUH TUSZ base URL
    base_url = "https://www.isip.piconepress.com/projects/tuh_eeg/downloads/tuh_eeg_seizure/"
    
    # Target directory
    output_dir = "data/tuh"
    os.makedirs(output_dir, exist_ok=True)
    
    # Specific patients to download (v2.0.3 structure)
    # These are patients with confirmed seizures
    patients = [
        "edf/train/01_tcp_ar/002/00000258",  # Patient with seizures
        "edf/train/01_tcp_ar/002/00000269",  # Patient with seizures  
        "edf/train/01_tcp_ar/003/00000351",  # Patient with seizures
    ]
    
    print(f"\n📂 Downloading {len(patients)} patients to: {output_dir}")
    print("   This may take 10-30 minutes depending on connection speed...")
    
    for i, patient_path in enumerate(patients, 1):
        print(f"\n[{i}/{len(patients)}] Downloading: {patient_path}")
        
        url = f"{base_url}{patient_path}/"
        local_path = os.path.join(output_dir, patient_path)
        os.makedirs(local_path, exist_ok=True)
        
        # Use wget for recursive download
        cmd = [
            "wget",
            "--recursive",
            "--no-parent",
            "--no-host-directories",
            "--cut-dirs=6",
            f"--user={username}",
            f"--password={password}",
            "--reject", "index.html*",
            "-P", local_path,
            url
        ]
        
        try:
            subprocess.run(cmd, check=True)
            print(f"   ✅ Downloaded: {patient_path}")
        except subprocess.CalledProcessError as e:
            print(f"   ❌ Failed: {e}")
        except FileNotFoundError:
            print("   ❌ wget not found. Trying alternative method...")
            download_with_requests(url, local_path, username, password)
    
    print("\n" + "=" * 60)
    print("✅ Download complete!")
    print(f"📂 Data location: {os.path.abspath(output_dir)}")
    print("=" * 60)


def download_with_requests(url, local_path, username, password):
    """Alternative download using requests library"""
    import requests
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin
    
    try:
        response = requests.get(url, auth=(username, password))
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.find_all('a')
        
        for link in links:
            href = link.get('href')
            if href and (href.endswith('.edf') or href.endswith('.tse') or href.endswith('.csv')):
                file_url = urljoin(url, href)
                file_path = os.path.join(local_path, href)
                
                print(f"      Downloading: {href}")
                file_response = requests.get(file_url, auth=(username, password))
                
                with open(file_path, 'wb') as f:
                    f.write(file_response.content)
                    
        print(f"   ✅ Downloaded via requests")
        
    except Exception as e:
        print(f"   ❌ Error: {e}")


if __name__ == "__main__":
    download_tuh_subset()