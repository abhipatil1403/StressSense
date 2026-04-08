from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class StressRequest(BaseModel):
    heart_rate: float
    spo2: float
    screen_time: float
    sleep_hours: float
    late_night_usage: Optional[bool] = False
    app_switches: Optional[int] = 0
    social_media_ratio: Optional[float] = 0.0
    top_apps: Optional[List[Dict[str, Any]]] = []
    history: Optional[List[dict]] = []

class AnalysisResponse(BaseModel):
    stress_level: str
    stress_score: float
    confidence: float
    hidden_stress: bool
    prediction: str
    recommendation: str
    behavioral_insight: Optional[str] = None
    trigger_ecg: bool = False  # NEW
    is_personalized: bool = False # NEW

class ECGRequest(BaseModel):
    ecg_signal: List[float]
    heart_rate: float

class ECGResponse(BaseModel):
    hrv: float
    status: str
    message: str

class FeedbackRequest(BaseModel):
    log_id: Optional[str] = None
    correct: bool
    user_comment: Optional[str] = None
    actual_stress_level: Optional[str] = None
    
    # Metadata for learning loop
    features_at_time: Optional[Dict[str, Any]] = None # Passed back from app
