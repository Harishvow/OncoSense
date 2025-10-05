import joblib
import numpy as np
import os

class GeneralHealthAI:
    def __init__(self, model_path="models/general_health_model.pkl"):
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
        else:
            self.model = None

    def predict(self, features: dict):
        X = np.array([[features["sleep_hours"],
                       features["steps_count"],
                       features["active_minutes"],
                       features["calories"],
                       features["water_intake"]]])

        if self.model:
            try:
                risk_class = int(self.model.predict(X)[0])
                risk_score = float(self.model.predict_proba(X).max() * 100)
            except Exception:
                risk_class = 0
                risk_score = 10.0
        else:
            # Fallback (manual rule-based)
            score = (10 - features["sleep_hours"]) * 5 \
                    + (8000 - features["steps_count"]) / 1000 \
                    + (features["calories"] / 2000) * 10 \
                    - (features["water_intake"] * 2)
            risk_score = max(0, min(100, score))
            if risk_score < 33:
                risk_class = 0
            elif risk_score < 66:
                risk_class = 1
            else:
                risk_class = 2

        # Convert class to label
        labels = {0: "Low", 1: "Medium", 2: "High"}
        label = labels.get(risk_class, "Unknown")

        # Simple health recommendation
        if label == "Low":
            recommendation = "✅ Keep up your good habits!"
        elif label == "Medium":
            recommendation = "⚠️ Try to improve your sleep or activity levels."
        else:
            recommendation = "🚨 You might be over-fatigued. Consult a doctor if this persists."

        return {
            "risk_score": round(risk_score, 2),
            "risk_label": label,
            "recommendation": recommendation
        }
