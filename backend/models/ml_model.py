import joblib
import os
import numpy as np
from sklearn.linear_model import LogisticRegression
from typing import List

MODEL_PATH = os.path.join(os.path.dirname(__file__), "stress_model.pkl")

class StressModel:
    def __init__(self):
        self.model = LogisticRegression()
        self._initialize_model()

    def _initialize_model(self):
        """Load model from disk or create a basic one."""
        if os.path.exists(MODEL_PATH):
            try:
                self.model = joblib.load(MODEL_PATH)
                # Check if model matches expected feature count (7)
                if self.model.n_features_in_ != 7:
                    print("Model feature mismatch (Old version). Retraining...")
                    self._train_initial_model()
            except:
                self._train_initial_model()
        else:
            self._train_initial_model()

    def _train_initial_model(self):
        """Train a dummy model with the expanded feature set (7 features)."""
        # Features: [hr, spo2, screen_time, sleep, late_night, switches_ph, sm_ratio]
        X = np.array([
            [70, 98, 2, 8, 0, 5, 0.1],   # Low stress
            [105, 95, 8, 4, 1, 35, 0.8], # High stress
            [80, 97, 4, 7, 0, 10, 0.3],  # Low stress
            [98, 96, 6, 5, 1, 20, 0.5],  # Medium-High stress
            [90, 98, 3, 7, 0, 40, 0.2]   # High switching stress
        ])
        y = np.array([0, 1, 0, 1, 1])
        self.model.fit(X, y)
        self.save()

    def predict(self, features: List[float]) -> float:
        """Returns probability of stress."""
        features_2d = np.array(features).reshape(1, -1)
        prob = self.model.predict_proba(features_2d)[0][1]
        return float(prob)

    def retrain(self, X_new: List[List[float]], y_new: List[int]):
        """Update model with new user feedback/data."""
        self.model.fit(X_new, y_new)
        self.save()

    def save(self):
        joblib.dump(self.model, MODEL_PATH)

# Singleton instance
stress_ml_model = StressModel()
