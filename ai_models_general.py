# ai_models_general.py
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

class GeneralHealthAI:
    def __init__(self, model_path="models/general_health_model.pkl"):
        self.model_path = model_path
        try:
            self.model = joblib.load(self.model_path)
        except Exception:
            self.model = None

    def train(self, X_train, y_train):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_train, y_train)
        joblib.dump(self.model, self.model_path)

    def predict(self, features: dict):
        """
        features: dict like {"sleep_hours": 7, "steps": 5000, ...}
        """
        if self.model is None:
            raise RuntimeError("Model not trained")
        # Build array in correct feature order
        X = np.array([list(features.values())])
        y_pred = self.model.predict(X)[0]
        prob = None
        if hasattr(self.model, "predict_proba"):
            prob = self.model.predict_proba(X)[0].max()

        # Map to risk level
        mapping = {0: "Low", 1: "Medium", 2: "High"}
        risk_level = mapping.get(y_pred, "Low")
        # You can build a “reason” or message
        message = f"Predicted risk: {risk_level}"
        return {
            "risk_level": risk_level,
            "risk_score": int(prob * 100) if prob is not None else 0,
            "message": message
        }
