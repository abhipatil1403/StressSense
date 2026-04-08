import numpy as np
from typing import List

def calculate_hrv(ecg_signal: List[float]) -> float:
    """
    Calculates HRV (Heart Rate Variability). 
    For simplicity, assume input is a list of RR intervals (ms).
    HRV is calculated as the Standard Deviation of NN intervals (SDNN).
    """
    if not ecg_signal or len(ecg_signal) < 2:
        return 0.0
    
    # Calculate SDNN
    sdnn = np.std(ecg_signal)
    return float(sdnn)

def validate_stress_with_hrv(hrv: float, threshold: float = 50.0) -> str:
    """
    If HRV is low, stress is likely confirmed.
    Typical threshold for 'stress' in SDNN is often < 50ms (context dependent).
    """
    if hrv < threshold:
        return "CONFIRMED"
    else:
        return "FALSE ALERT"
