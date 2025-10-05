# ai_assistant.py
from datetime import datetime

class AIAssistant:
    def __init__(self):
        self.messages = {
            "low": [
                "You're doing well today 💙 Keep it up!",
                "Great job maintaining your health routine!",
            ],
            "medium": [
                "We noticed mild changes. Take rest and drink enough water 🌿",
                "Your fatigue seems higher than usual — consider light stretching and sleep early."
            ],
            "high": [
                "⚠️ Your symptoms look critical. Please contact your doctor immediately.",
                "🚨 Immediate attention needed — we’ve notified your medical team."
            ]
        }

    def generate_response(self, risk_level):
        """Return a friendly, supportive AI message."""
        import random
        return random.choice(self.messages[risk_level.lower()])

    def doctor_alert_message(self, patient_name, risk_reason):
        return f"🚨 Alert: {patient_name} shows {risk_reason}. Please review latest check-in data."

# global instance
ai_assistant = AIAssistant()
