def detect_hidden_stress(avg_hr: float, hrv: float, screen_time: float, sleep: float) -> bool:
    """
    Detects stress which is physiological but not obvious from behavior.
    If HR is high and HRV is low, but screen time and sleep look normal.
    """
    is_physiological_stressed = (avg_hr > 90 and hrv < 45)
    is_behavior_normal = (screen_time < 4 and sleep > 7)
    
    if is_physiological_stressed and is_behavior_normal:
        return True
    return False
