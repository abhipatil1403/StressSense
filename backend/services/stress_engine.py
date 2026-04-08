from typing import Dict, Any

DEFAULT_WEIGHTS = {
    "hr_weight": 40.0,
    "sm_weight": 15.0,
    "switches_weight": 20.0,
    "sleep_weight": 30.0,
    "screen_weight": 15.0
}

def calculate_stress_score(heart_rate: float, screen_time: float, sleep_duration: float, 
                           app_switches: int = 0, social_media_ratio: float = 0.0,
                           custom_weights: Dict[str, float] = None) -> float:
    """
    Calculates a stress score. Uses custom_weights if provided for personalization.
    """
    w = custom_weights if custom_weights else DEFAULT_WEIGHTS
    score = 0
    
    # 1. Heart Rate Component
    if heart_rate > 110:
        score += w.get("hr_weight", 40.0)
    elif heart_rate > 95:
        score += w.get("hr_weight", 40.0) * 0.6
    elif heart_rate > 85:
        score += w.get("hr_weight", 40.0) * 0.25

    # 2. Screen Time Component
    if screen_time > 8:
        score += w.get("screen_weight", 15.0)
    elif screen_time > 5:
        score += w.get("screen_weight", 15.0) * 0.3

    # 3. Sleep Component
    if sleep_duration < 4:
        score += w.get("sleep_weight", 30.0)
    elif sleep_duration < 6:
        score += w.get("sleep_weight", 30.0) * 0.6
    elif sleep_duration < 7:
        score += w.get("sleep_weight", 30.0) * 0.3

    # 4. Behavioral: Social Media Ratio
    if social_media_ratio > 0.6:
        score += w.get("sm_weight", 15.0)
    elif social_media_ratio > 0.4:
        score += w.get("sm_weight", 15.0) * 0.5
    
    # 5. Behavioral: App Switching
    switches_per_hour = app_switches / max(screen_time, 0.1)
    if switches_per_hour > 25:
        score += w.get("switches_weight", 20.0)
    elif switches_per_hour > 15:
        score += w.get("switches_weight", 20.0) * 0.5
        
    return float(min(score, 100))

def adjust_weights_based_on_feedback(current_weights: Dict[str, float], 
                                     behavior_data: Dict[str, Any], 
                                     is_correct: bool) -> Dict[str, float]:
    """
    Personalization logic: If user says 'No' to a stress alert, reduce the weights
    of the behavioral signals that triggered it.
    """
    if is_correct:
        return current_weights # No change needed if system was right
    
    new_weights = current_weights.copy()
    reduction_factor = 0.85 # Reduce weight by 15%
    
    # Identify what triggered the alert and reduce its importance
    if behavior_data.get('social_media_ratio', 0.0) > 0.4:
        new_weights['sm_weight'] = round(new_weights.get('sm_weight', 15.0) * reduction_factor, 2)
        
    if (behavior_data.get('app_switches', 0) / max(behavior_data.get('screen_time', 1), 0.1)) > 15:
        new_weights['switches_weight'] = round(new_weights.get('switches_weight', 20.0) * reduction_factor, 2)
    
    return new_weights

def get_stress_level(score: float) -> str:
    if score >= 60:
        return "HIGH"
    elif score >= 30:
        return "MODERATE"
    else:
        return "LOW"

def generate_behavioral_insight(switches_per_hour: float, social_media_ratio: float) -> str:
    insights = []
    if social_media_ratio > 0.6:
        insights.append("High social media usage detected (potential dopamine loop).")
    if switches_per_hour > 25:
        insights.append("Frequent app switching indicates high cognitive fragmentation.")
    
    if not insights:
        return "Usage patterns appear balanced."
    return " ".join(insights)
