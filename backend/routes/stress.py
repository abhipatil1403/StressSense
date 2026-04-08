from fastapi import APIRouter, HTTPException
from schemas.request_response import StressRequest, AnalysisResponse, ECGRequest, ECGResponse, FeedbackRequest
from services.stress_engine import (
    calculate_stress_score, get_stress_level, 
    generate_behavioral_insight, adjust_weights_based_on_feedback,
    DEFAULT_WEIGHTS
)
from services.prediction import predict_tomorrow_risk
from services.ecg_analysis import calculate_hrv, validate_stress_with_hrv
from services.hidden_stress import detect_hidden_stress
from models.ml_model import stress_ml_model
from utils.feature_engineering import extract_features
from services.database import supabase_client
import json

router = APIRouter()

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_stress(request: StressRequest):
    custom_weights = DEFAULT_WEIGHTS
    is_personalized = False

    # 1. Fetch Personalized Weights
    if supabase_client:
        try:
            settings_res = supabase_client.table("user_settings").select("*").eq("id", "default_user").execute()
            if settings_res.data:
                db_weights = settings_res.data[0]
                custom_weights = {
                    "hr_weight": db_weights.get("hr_weight", 40.0),
                    "sm_weight": db_weights.get("sm_weight", 15.0),
                    "switches_weight": db_weights.get("switches_weight", 20.0),
                    "sleep_weight": db_weights.get("sleep_weight", 30.0),
                    "screen_weight": db_weights.get("screen_weight", 15.0)
                }
                is_personalized = True
        except Exception as e:
            print(f"Error fetching weights: {e}")

    # 2. Handle History
    history = request.history
    if not history and supabase_client:
        try:
            response = supabase_client.table("stress_logs").select("sleep_hours").order("created_at", desc=True).limit(2).execute()
            history = response.data
        except Exception as e:
            print(f"Error fetching history: {e}")
            history = []

    # 3. Rule-Based Score (Personalized)
    rule_score = calculate_stress_score(
        heart_rate=request.heart_rate,
        screen_time=request.screen_time,
        sleep_duration=request.sleep_hours,
        app_switches=request.app_switches,
        social_media_ratio=request.social_media_ratio,
        custom_weights=custom_weights
    )
    rule_level = get_stress_level(rule_score)

    # 4. ML Probability
    features = extract_features(request.dict())
    ml_prob = stress_ml_model.predict(features)
    confidence = 0.7 + (ml_prob * 0.3) if ml_prob > 0.5 else 0.7 + ((1-ml_prob) * 0.1)

    # 5. Prediction & Insight
    prediction = predict_tomorrow_risk(history)
    switches_per_hour = request.app_switches / max(request.screen_time, 0.1)
    insight = generate_behavioral_insight(switches_per_hour, request.social_media_ratio)

    # 6. ECG Trigger System
    # Trigger if score is HIGH or abnormal HR detected
    trigger_ecg = (rule_level == "HIGH" or request.heart_rate > 108)

    # 7. Recommendation
    if rule_level == "HIGH":
        recommendation = "High stress detected. Please take a 5-minute deep breathing break. Consider an ECG scan."
    elif rule_level == "MODERATE":
        recommendation = "You're slightly stressed. Maybe step away from the screen for a bit."
    else:
        recommendation = "You're doing great! Keep it up."

    # 8. PERSIST TO DATABASE
    if supabase_client:
        try:
            log_data = {
                "heart_rate": request.heart_rate,
                "spo2": request.spo2,
                "screen_time": request.screen_time,
                "sleep_hours": request.sleep_hours,
                "stress_level": rule_level,
                "stress_score": rule_score,
                "confidence": round(confidence * 100, 1),
                "hidden_stress": False, # Simplified for now
                "prediction": prediction,
                "app_switches": request.app_switches,
                "social_media_ratio": request.social_media_ratio,
                "top_apps": request.top_apps
            }
            supabase_client.table("stress_logs").insert(log_data).execute()
        except Exception as e:
            print(f"Error saving log: {e}")

    return AnalysisResponse(
        stress_level=rule_level,
        stress_score=rule_score,
        confidence=round(confidence * 100, 1),
        hidden_stress=False,
        prediction=prediction,
        recommendation=recommendation,
        behavioral_insight=insight,
        trigger_ecg=trigger_ecg,
        is_personalized=is_personalized
    )

@router.post("/feedback")
async def handle_feedback(request: FeedbackRequest):
    if not supabase_client:
        raise HTTPException(status_code=500, detail="Database not available")

    # 1. Save standard feedback
    try:
        feedback_data = {
            "correct": request.correct,
            "actual_stress_level": request.actual_stress_level,
            "user_comment": request.user_comment
        }
        supabase_client.table("user_feedback").insert(feedback_data).execute()
    except Exception as e:
        print(f"Error saving feedback: {e}")

    # 2. RUN LEARNING LOOP (If system was wrong)
    if not request.correct and request.features_at_time:
        try:
            # Fetch current weights
            settings_res = supabase_client.table("user_settings").select("*").eq("id", "default_user").execute()
            if settings_res.data:
                current_weights = settings_res.data[0]
                
                # Adjust weights
                new_weights = adjust_weights_based_on_feedback(
                    current_weights, 
                    request.features_at_time, 
                    request.correct
                )
                
                # Save adjusted weights
                supabase_client.table("user_settings").update(new_weights).eq("id", "default_user").execute()
                print("System logic adjusted: Personalization updated based on feedback.")
        except Exception as e:
            print(f"Error in learning loop: {e}")

    return {"status": "success", "message": "Feedback received and logic adjusted."}

@router.post("/ecg-validate", response_model=ECGResponse)
async def validate_ecg(request: ECGRequest):
    hrv = calculate_hrv(request.ecg_signal)
    status = validate_stress_with_hrv(hrv)
    return ECGResponse(hrv=round(hrv, 2), status=status, message="ECG Validation successful.")
