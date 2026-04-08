from typing import Dict, Any, List
import pandas as pd

def extract_features(data: Dict[str, Any]) -> List[float]:
    """
    Converts a dictionary of data into a flat list of features for ML prediction.
    Enhanced Features (7): heart_rate, spo2, screen_time, sleep_hours, late_night_usage, 
                           switches_per_hour, social_media_ratio
    """
    screen_time = float(data.get('screen_time', 4))
    app_switches = float(data.get('app_switches', 0))
    switches_per_hour = app_switches / max(screen_time, 0.1)
    
    return [
        float(data.get('heart_rate', 70)),
        float(data.get('spo2', 98)),
        screen_time,
        float(data.get('sleep_hours', 7)),
        1.0 if data.get('late_night_usage', False) else 0.0,
        switches_per_hour,
        float(data.get('social_media_ratio', 0.0))
    ]

def prepare_batch_features(history: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Converts history into a DataFrame for batch processing or training.
    """
    df = pd.DataFrame(history)
    # Ensure columns exist
    cols = ['heart_rate', 'spo2', 'screen_time', 'sleep_hours', 'late_night_usage', 'app_switches', 'social_media_ratio']
    for col in cols:
        if col not in df.columns:
            df[col] = 0
            
    # Calculate switches per hour for the whole df
    df['switches_per_hour'] = df['app_switches'] / df['screen_time'].replace(0, 0.1)
    
    final_cols = ['heart_rate', 'spo2', 'screen_time', 'sleep_hours', 'late_night_usage', 'switches_per_hour', 'social_media_ratio']
    return df[final_cols]
