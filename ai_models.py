# ai_models.py
import numpy as np
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib


class CancerRiskAI:
    """Enhanced AI model for cancer patient risk assessment"""

    def __init__(self):
        # Isolation Forest for anomaly detection
        self.anomaly_model = IsolationForest(
            contamination=0.15,
            n_estimators=200,
            max_samples='auto',
            random_state=42
        )

        # Random Forest for risk classification
        self.risk_classifier = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )

        self.scaler = StandardScaler()

        # Enhanced training data with more realistic patterns
        # Features: [pain, fatigue, sleep, headache, nausea, appetite_loss]
        X_train_anomaly = np.array([
            # Low risk patterns
            [2, 2, 8, 1, 1, 2], [1, 3, 7, 2, 1, 1], [3, 2, 7.5, 1, 2, 2],
            [2, 3, 8, 1, 1, 1], [1, 2, 8.5, 0, 1, 1], [2, 2, 7, 1, 2, 2],

            # Medium risk patterns
            [4, 5, 6, 3, 4, 4], [5, 4, 6.5, 4, 3, 5], [4, 6, 5.5, 3, 4, 4],
            [5, 5, 6, 4, 4, 5], [4, 5, 6, 3, 5, 4], [5, 6, 5, 4, 4, 5],

            # High risk patterns (anomalies)
            [8, 9, 3, 8, 8, 9], [9, 8, 2, 9, 9, 8], [8, 8, 3.5, 7, 8, 9],
            [9, 9, 2.5, 8, 9, 9], [7, 8, 4, 8, 7, 8], [8, 9, 3, 9, 8, 9],

            # Additional varied patterns
            [3, 4, 7, 2, 3, 3], [6, 5, 5, 5, 5, 6], [2, 3, 8, 1, 2, 2],
            [7, 7, 4, 6, 6, 7], [3, 3, 7, 2, 2, 3], [6, 6, 5, 5, 5, 6],
            [1, 2, 8, 1, 1, 1], [8, 8, 3, 7, 7, 8], [4, 4, 6, 3, 3, 4],
            [7, 6, 4, 6, 6, 7], [2, 2, 7.5, 1, 2, 2], [5, 5, 5.5, 4, 4, 5]
        ])

        # Fit anomaly detection model
        self.anomaly_model.fit(X_train_anomaly)

        # Training data for risk classification
        # Labels: 0=Low, 1=Medium, 2=High
        X_train_class = X_train_anomaly
        y_train = np.array([
            0, 0, 0, 0, 0, 0,  # Low risk
            1, 1, 1, 1, 1, 1,  # Medium risk
            2, 2, 2, 2, 2, 2,  # High risk
            0, 1, 0, 2, 0, 1,  # Additional mixed
            0, 2, 1, 2, 0, 1  # Additional mixed
        ])

        # Scale and train classifier
        X_scaled = self.scaler.fit_transform(X_train_class)
        self.risk_classifier.fit(X_scaled, y_train)

        # Enhanced symptom weights
        self.symptom_weights = {
            'severe_pain': 35,
            'breathing_difficulty': 40,
            'persistent_fever': 30,
            'severe_bleeding': 45,
            'neurological_symptoms': 45,
            'severe_headache': 35,
            'severe_fatigue': 30,
            'loss_of_appetite': 25,
            'persistent_nausea': 25,
            'confusion': 40,
            'seizures': 50,
            'vision_changes': 35,
            'severe_dizziness': 30,
            'chest_pain': 40,
        }

        # Cancer-specific risk multipliers
        self.cancer_multipliers = {
            'brain': {'headache': 1.5, 'vision': 1.8, 'dizziness': 1.6, 'neurological': 2.0},
            'lung': {'breathing': 1.8, 'chest_pain': 1.7, 'fatigue': 1.3},
            'breast': {'pain': 1.2, 'fatigue': 1.2},
            'colon': {'appetite': 1.4, 'nausea': 1.3, 'fatigue': 1.2},
            'general': {'pain': 1.0, 'fatigue': 1.0}
        }

    def calculate_risk(self, pain_level, fatigue_level, sleep_hours,
                       cancer_type="general", headache_level=0,
                       vision_issue="no", dizziness="no", exercise_done="yes",
                       nausea_level=0, appetite_loss=0, breathing_difficulty="no",
                       confusion="no", chest_pain="no"):
        """
        Calculate comprehensive risk score with enhanced accuracy

        Parameters:
        - pain_level: 0-10
        - fatigue_level: 0-10
        - sleep_hours: 0-12
        - headache_level: 0-10
        - nausea_level: 0-10
        - appetite_loss: 0-10
        - Other boolean symptoms: "yes"/"no"
        """

        # Prepare feature vector
        features = np.array([[
            pain_level,
            fatigue_level,
            sleep_hours,
            headache_level,
            nausea_level,
            appetite_loss
        ]])

        # 1. Anomaly Detection Score
        anomaly_pred = self.anomaly_model.predict(features)[0]
        anomaly_score = self.anomaly_model.score_samples(features)[0]

        # 2. ML Classification
        features_scaled = self.scaler.transform(features)
        risk_class = self.risk_classifier.predict(features_scaled)[0]
        risk_proba = self.risk_classifier.predict_proba(features_scaled)[0]

        # 3. Rule-based calculation
        base_score = self._calculate_base_score(
            pain_level, fatigue_level, sleep_hours,
            headache_level, nausea_level, appetite_loss
        )

        # 4. Cancer-specific adjustments
        cancer_adjustment = self._calculate_cancer_specific_risk(
            cancer_type, pain_level, fatigue_level, headache_level,
            vision_issue, dizziness, breathing_difficulty, chest_pain, confusion
        )

        # 5. Lifestyle factors
        lifestyle_penalty = 0
        if exercise_done == "no" and fatigue_level > 6:
            lifestyle_penalty = 12
        if sleep_hours < 5:
            lifestyle_penalty += 15
        elif sleep_hours < 6:
            lifestyle_penalty += 8

        # 6. Critical symptom flags
        critical_score = self._check_critical_symptoms(
            pain_level, fatigue_level, headache_level,
            breathing_difficulty, confusion, chest_pain
        )

        # Combine scores with weights
        ml_score = risk_class * 35 + (risk_proba[risk_class] * 15)
        anomaly_bonus = 20 if anomaly_pred == -1 else 0

        final_score = (
                base_score * 0.3 +
                ml_score * 0.25 +
                cancer_adjustment * 0.2 +
                lifestyle_penalty * 0.1 +
                critical_score * 0.15 +
                anomaly_bonus
        )

        final_score = max(0, min(100, int(final_score)))

        # Determine risk level with confidence
        risk_level, alert_flag, reason = self._determine_risk_level(
            final_score, risk_proba, anomaly_pred, cancer_type
        )

        return {
            'risk_score': final_score,
            'risk_level': risk_level,
            'alert_flag': alert_flag,
            'reason': reason,
            'ml_confidence': float(max(risk_proba)),
            'anomaly_detected': bool(anomaly_pred == -1),
            'critical_symptoms': critical_score > 0
        }

    def _calculate_base_score(self, pain, fatigue, sleep, headache, nausea, appetite):
        """Calculate base risk score from vital parameters"""
        score = 0

        # Pain contribution (0-25 points)
        score += (pain / 10) * 25

        # Fatigue contribution (0-25 points)
        score += (fatigue / 10) * 25

        # Sleep quality (0-20 points, inverse)
        if sleep < 5:
            score += 20
        elif sleep < 6:
            score += 15
        elif sleep < 7:
            score += 10
        elif sleep > 9:
            score += 5

        # Additional symptoms (0-30 points)
        score += (headache / 10) * 10
        score += (nausea / 10) * 10
        score += (appetite / 10) * 10

        return score

    def _calculate_cancer_specific_risk(self, cancer_type, pain, fatigue,
                                        headache, vision, dizziness,
                                        breathing, chest_pain, confusion):
        """Apply cancer-specific risk adjustments"""
        cancer_lower = cancer_type.lower()
        score = 0

        if "brain" in cancer_lower:
            score += headache * 4
            score += 25 if vision == "yes" else 0
            score += 20 if dizziness == "yes" else 0
            score += 30 if confusion == "yes" else 0

        elif "lung" in cancer_lower:
            score += 35 if breathing == "yes" else 0
            score += 30 if chest_pain == "yes" else 0
            score += fatigue * 2

        elif "breast" in cancer_lower:
            score += pain * 2
            score += fatigue * 1.5

        elif "colon" in cancer_lower or "stomach" in cancer_lower:
            score += pain * 1.5
            score += fatigue * 1.5

        else:  # General
            score += pain * 1.2
            score += fatigue * 1.2

        return min(score, 40)  # Cap at 40 points

    def _check_critical_symptoms(self, pain, fatigue, headache,
                                 breathing, confusion, chest_pain):
        """Check for critical symptoms requiring immediate attention"""
        critical_score = 0

        if pain >= 9 or fatigue >= 9 or headache >= 9:
            critical_score += 25
        elif pain >= 8 or fatigue >= 8 or headache >= 8:
            critical_score += 15

        if breathing == "yes":
            critical_score += 20
        if confusion == "yes":
            critical_score += 25
        if chest_pain == "yes":
            critical_score += 20

        return min(critical_score, 50)

    def _determine_risk_level(self, score, probabilities, anomaly, cancer_type):
        """Determine final risk level with reasoning"""

        if score >= 75 or anomaly == -1:
            risk_level = "High"
            alert_flag = 2
            reason = "Critical health indicators detected - immediate medical attention recommended"

        elif score >= 50:
            risk_level = "Medium"
            alert_flag = 1

            if max(probabilities) > 0.7:
                reason = "Moderate health concerns with high confidence - close monitoring required"
            else:
                reason = "Moderate health concerns detected - schedule doctor consultation"

        else:
            risk_level = "Low"
            alert_flag = 0

            if score < 25:
                reason = "Stable condition - continue current care plan"
            else:
                reason = "Generally stable - maintain medication adherence"

        return risk_level, alert_flag, reason

    def save_model(self, filepath='cancer_risk_model.pkl'):
        """Save trained model to file"""
        model_data = {
            'anomaly_model': self.anomaly_model,
            'risk_classifier': self.risk_classifier,
            'scaler': self.scaler
        }
        joblib.dump(model_data, filepath)

    def load_model(self, filepath='cancer_risk_model.pkl'):
        """Load trained model from file"""
        model_data = joblib.load(filepath)
        self.anomaly_model = model_data['anomaly_model']
        self.risk_classifier = model_data['risk_classifier']
        self.scaler = model_data['scaler']


# Global AI instance
risk_ai = CancerRiskAI()

# Example usage
if __name__ == "__main__":
    # Test case 1: Low risk patient
    result1 = risk_ai.calculate_risk(
        pain_level=2,
        fatigue_level=3,
        sleep_hours=7.5,
        cancer_type="breast",
        headache_level=1,
        nausea_level=1,
        appetite_loss=2
    )
    print("Low Risk Patient:", result1)

    # Test case 2: High risk patient
    result2 = risk_ai.calculate_risk(
        pain_level=8,
        fatigue_level=9,
        sleep_hours=3,
        cancer_type="brain",
        headache_level=9,
        vision_issue="yes",
        dizziness="yes",
        confusion="yes",
        nausea_level=7,
        appetite_loss=8
    )
    print("\nHigh Risk Patient:", result2)

    # Test case 3: Medium risk patient
    result3 = risk_ai.calculate_risk(
        pain_level=5,
        fatigue_level=6,
        sleep_hours=5.5,
        cancer_type="lung",
        breathing_difficulty="yes",
        headache_level=4,
        nausea_level=4,
        appetite_loss=5,
        exercise_done="no"
    )
    print("\nMedium Risk Patient:", result3)