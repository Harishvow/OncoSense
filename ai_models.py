# ai_models.py
import numpy as np
from sklearn.ensemble import IsolationForest


class CancerRiskAI:
    """AI model for cancer patient risk assessment"""

    def __init__(self):
        self.model = IsolationForest(contamination=0.15, random_state=42)
        X_train = np.array([
            [3, 4, 8], [2, 3, 7], [4, 5, 6], [5, 6, 8], [1, 2, 9],
            [6, 7, 5], [3, 3, 8], [4, 4, 7], [2, 2, 9], [5, 5, 6]
        ])
        self.model.fit(X_train)

        self.symptom_weights = {
            'severe_pain': 30,
            'breathing_difficulty': 35,
            'persistent_fever': 30,
            'severe_bleeding': 40,
            'neurological_symptoms': 40,
            'severe_headache': 30,
            'severe_fatigue': 25,
            'loss_of_appetite': 20,
            'persistent_nausea': 20,
        }

    def calculate_risk(self, pain_level, fatigue_level, sleep_hours,
                       cancer_type="general", headache_level=0,
                       vision_issue="no", dizziness="no", exercise_done="yes"):
        """Calculate comprehensive risk score"""

        # Base risk from ML model
        X = np.array([[pain_level, fatigue_level, sleep_hours]])
        anomaly = self.model.predict(X)[0]

        # Calculate base score
        base_score = (pain_level * 10 + fatigue_level * 10 - sleep_hours * 2) / 2
        base_score = max(0, min(100, int(base_score)))

        # Brain tumor specific adjustments
        if "brain" in cancer_type.lower():
            brain_risk = (headache_level * 15 +
                          (20 if vision_issue == "yes" else 0) +
                          (20 if dizziness == "yes" else 0))
            base_score = min(95, base_score + brain_risk)

        # Exercise and lifestyle factors
        if exercise_done == "no" and fatigue_level > 6:
            base_score = min(95, base_score + 10)

        # Anomaly detection bonus
        if anomaly == -1:
            base_score = min(95, base_score + 15)

        # Determine risk level and alert
        if base_score >= 70:
            risk_level = "High"
            alert_flag = 2
            reason = "Critical symptoms detected - immediate attention needed"
        elif base_score >= 40:
            risk_level = "Medium"
            alert_flag = 1
            reason = "Moderate health concerns - monitor closely"
        else:
            risk_level = "Low"
            alert_flag = 0
            reason = "Stable condition - continue current care"

        return {
            'risk_score': base_score,
            'risk_level': risk_level,
            'alert_flag': alert_flag,
            'reason': reason
        }


# Global AI instance
risk_ai = CancerRiskAI()