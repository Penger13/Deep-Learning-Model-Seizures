"""
Configuration settings
"""

import torch


class Config:
    # Paths
    DATA_PATH = 'data/chbmit'  # Base path for all patients
    MODEL_SAVE_PATH = 'seizure_model.pth'
    
    # Preprocessing
    SAMPLING_RATE = 256
    LOW_FREQ = 0.5
    HIGH_FREQ = 50
    
    # Segmentation
    WINDOW_SEC = 4
    OVERLAP = 0.5
    
    # Training
    BATCH_SIZE = 32
    LEARNING_RATE = 0.001
    EPOCHS = 20
    TEST_SIZE = 0.2
    VAL_SIZE = 0.2
    RANDOM_STATE = 42
    
    # Device
    DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')