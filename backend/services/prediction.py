from typing import List

def predict_tomorrow_risk(history: List[dict]) -> str:
    """
    Predicts tomorrow's stress risk based on sleep patterns over the last 2+ days.
    History is expected to be a list of dicts with 'sleep_hours'.
    """
    if not history or len(history) < 2:
        return "INSUFFICIENT DATA"
    
    # Get last two days of sleep
    last_two_days = history[-2:]
    sleep_day1 = last_two_days[0].get('sleep_hours', 8)
    sleep_day2 = last_two_days[1].get('sleep_hours', 8)
    
    if sleep_day1 < 5 and sleep_day2 < 5:
        return "HIGH RISK TOMORROW"
    elif sleep_day2 < 6:
        return "MODERATE RISK TOMORROW"
    
    return "LOW RISK TOMORROW"

def calculate_risk_score(sleep_duration: float, sleep_deficit: float, late_night_usage: bool) -> float:
    risk_score = 0
    
    if sleep_duration < 5:
        risk_score += 30
    
    if sleep_deficit > 2:
        risk_score += 20
        
    if late_night_usage:
        risk_score += 15
        
    return float(risk_score)
