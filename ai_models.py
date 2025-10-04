# ai_models.py
"""
AI Models for OncoSense - Cancer Patient Monitoring & Risk Prediction
Author: Harish Chidamparam
"""

import numpy as np
import pytesseract
import re
from PIL import Image
from sklearn.ensemble import IsolationForest

# -------------------------------
# 1️⃣ AI MODEL: Health Anomaly Detection
# -------------------------------

class HealthAnomalyModel:
    def __init__(self):
        # Pre-train a lightweight Isolation Forest model (mock)
        # Pain, fatigue, sleep hours normalized
        X = np.array([
            [3, 4, 8],  # normal day
            [2, 3, 7],
            [4, 5, 6],
            [5, 6, 8],
            [1, 2, 9],
        ])
        self.model = IsolationForest(contamination=0.15, random_state=42)
        self.model.fit(X)

    def predict_risk(self, pain, fatigue, sleep):
        """Return risk score and flag (0=Normal, 1=Warning, 2=Critical)."""
        X_new = np.array([[pain, fatigue, sleep]])
        pred = self.model.predict(X_new)[0]  # -1 = anomaly
        score = (pain * 10 + fatigue * 10 - sleep * 2) / 2  # simple risk formula
        score = max(0, min(100, int(score)))  # normalize 0-100

        if pred == -1 or score >= 70:
            risk_level = "High"
            alert_flag = 2
        elif score >= 40:
            risk_level = "Medium"
            alert_flag = 1
        else:
            risk_level = "Low"
            alert_flag = 0

        return {
            "risk_level": risk_level,
            "risk_score": score,
            "alert_flag": alert_flag
        }

# Initialize globally so model is reused
health_ai_model = HealthAnomalyModel()

# -------------------------------
# 2️⃣ AI MODEL: Prescription OCR + NLP Extraction
# -------------------------------

def extract_prescription_text(image_path: str):
    """Extract raw text from a prescription image using OCR."""
    text = pytesseract.image_to_string(Image.open(image_path))
    return text.strip()


def extract_medicine_details(text: str):
    """Use regex and keyword extraction to identify medicines and dosage."""
    # Match medicine names and dosage patterns (very simple demo pattern)
    medicines = re.findall(r'\b[A-Z][a-zA-Z]+\s?\d*mg\b', text)
    dosages = re.findall(r'\b\d+\s?(times|x|per)\s?(day|week)\b', text)
    instructions = re.findall(r'(after|before)\s(meal)', text)

    return {
        "medicines": medicines or ["No clear medicines detected"],
        "dosages": dosages or ["Not specified"],
        "instructions": [" ".join(i) for i in instructions] or ["No special instructions"]
    }

# -------------------------------
# 3️⃣ AI HELPER: Combined Risk + Alert Decision
# -------------------------------

def analyze_patient_health(pain, fatigue, sleep, appetite="Normal", exercise="Yes"):
    """
    Combine rule-based + ML model results for a smarter risk decision.
    """
    model_result = health_ai_model.predict_risk(pain, fatigue, sleep)
    reason = "Stable health"

    # Add simple logical rules
    if appetite == "Low" and model_result["risk_level"] == "Medium":
        model_result["risk_level"] = "High"
        reason = "Low appetite + moderate fatigue"
    elif exercise == "No" and fatigue > 6:
        model_result["risk_level"] = "High"
        reason = "Fatigue with inactivity"
    elif fatigue > 4:
        reason = "Moderate fatigue detected"
    elif pain > 7:
        reason = "Severe pain detected"

    return {
        "risk_score": model_result["risk_score"],
        "risk_level": model_result["risk_level"],
        "alert_flag": model_result["alert_flag"],
        "reason": reason
    }

# -------------------------------
# 4️⃣ TEST DEMO
# -------------------------------
if __name__ == "__main__":
    # Simulate a patient input
    result = analyze_patient_health(pain=7, fatigue=8, sleep=4, appetite="Low", exercise="No")
    print("AI Analysis →", result)

    # OCR test
    try:
        text = extract_prescription_text("prescription_sample.jpg")
        meds = extract_medicine_details(text)
        print("\nExtracted Text:\n", text)
        print("\nStructured Data:\n", meds)
    except Exception as e:
        print("OCR Test Skipped (No Image Found):", e)
