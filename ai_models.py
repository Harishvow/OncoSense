# ai_models.py
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import json


class CancerPredictionAI:
    """AI model for cancer risk prediction"""

    def __init__(self):
        # Try to load existing model, or create new one
        try:
            self.model = joblib.load('cancer_prediction_model.pkl')
        except:
            self.model = self._create_initial_model()
            joblib.dump(self.model, 'cancer_prediction_model.pkl')

        self.feature_names = [
            'Age', 'BMI', 'SleepHours', 'ExerciseMins',
            'Steps', 'Smoking', 'AlcoholIntake', 'Stress',
            'WaterIntake', 'CancerHistory'
        ]

    def _create_initial_model(self):
        """Create a simple RandomForest model"""
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )

        # Dummy training data (replace with real data later)
        X_dummy = np.array([
            [45, 25, 7, 30, 8000, 0, 0, 5, 2.5, 0],
            [55, 28, 6, 15, 5000, 1, 1, 7, 1.5, 1],
            [35, 22, 8, 60, 12000, 0, 0, 3, 3.0, 0],
            [60, 30, 5, 10, 3000, 1, 1, 9, 1.0, 1],
            [50, 26, 7, 45, 10000, 0, 0, 4, 2.5, 0],
        ])
        y_dummy = np.array([0, 1, 0, 1, 0])

        model.fit(X_dummy, y_dummy)
        return model

    def predict(self, user_data):
        """
        Predict cancer risk probability

        Args:
            user_data: dict with user metrics

        Returns:
            dict with probability, category, and risk factors
        """

        # Calculate BMI
        height_m = user_data.get('height', 170) / 100
        weight_kg = user_data.get('weight', 70)
        bmi = weight_kg / (height_m ** 2)

        # Prepare features
        features = [
            user_data.get('age', 30),
            bmi,
            user_data.get('sleep_hours', 7),
            user_data.get('exercise_minutes', 30),
            user_data.get('steps_count', 5000),
            1 if user_data.get('smoking', False) else 0,
            1 if user_data.get('alcohol', False) else 0,
            user_data.get('stress_level', 5),
            user_data.get('water_intake', 2.0),
            1 if user_data.get('family_cancer_history', False) else 0
        ]

        # Create DataFrame
        X = pd.DataFrame([features], columns=self.feature_names)

        # Predict probability
        probability = self.model.predict_proba(X)[0][1]

        # Categorize risk
        if probability < 0.3:
            category = "Low Risk"
            color = "green"
            message = "Great! Keep maintaining your healthy lifestyle."
        elif probability < 0.6:
            category = "Moderate Risk"
            color = "orange"
            message = "Some areas need improvement. Let's work on them together!"
        else:
            category = "High Risk"
            color = "red"
            message = "We recommend consulting a healthcare professional for screening."

        # Identify top risk factors
        risk_factors = self._identify_risk_factors(user_data, features)

        return {
            'probability': round(probability, 3),
            'percentage': round(probability * 100, 1),
            'category': category,
            'color': color,
            'message': message,
            'risk_factors': risk_factors,
            'bmi': round(bmi, 1)
        }

    def _identify_risk_factors(self, user_data, features):
        """Identify main contributing risk factors"""
        factors = []

        age = user_data.get('age', 30)
        if age > 50:
            factors.append({
                'factor': 'Age',
                'impact': 'High',
                'value': f'{age} years',
                'recommendation': 'Regular health screenings recommended'
            })

        if user_data.get('smoking', False):
            factors.append({
                'factor': 'Smoking',
                'impact': 'Very High',
                'value': 'Yes',
                'recommendation': 'Consider smoking cessation programs'
            })

        if user_data.get('exercise_minutes', 30) < 30:
            factors.append({
                'factor': 'Low Physical Activity',
                'impact': 'Moderate',
                'value': f"{user_data.get('exercise_minutes', 0)} min/day",
                'recommendation': 'Aim for 30+ minutes daily'
            })

        if user_data.get('sleep_hours', 7) < 6:
            factors.append({
                'factor': 'Poor Sleep',
                'impact': 'Moderate',
                'value': f"{user_data.get('sleep_hours', 0)} hours",
                'recommendation': 'Try to get 7-8 hours nightly'
            })

        if user_data.get('stress_level', 5) >= 7:
            factors.append({
                'factor': 'High Stress',
                'impact': 'Moderate',
                'value': f"{user_data.get('stress_level', 0)}/10",
                'recommendation': 'Practice stress management techniques'
            })

        if user_data.get('family_cancer_history', False):
            factors.append({
                'factor': 'Family History',
                'impact': 'High',
                'value': 'Yes',
                'recommendation': 'Annual cancer screening recommended'
            })

        return factors[:5]  # Top 5 factors


class HealthScoreCalculator:
    """Calculate overall health score (0-100)"""

    @staticmethod
    def calculate(user_data):
        score = 50  # Base score

        # Sleep (max +15)
        sleep = user_data.get('sleep_hours', 7)
        if 7 <= sleep <= 8:
            score += 15
        elif 6 <= sleep <= 9:
            score += 10
        else:
            score += 5

        # Exercise (max +20)
        exercise = user_data.get('exercise_minutes', 0)
        if exercise >= 60:
            score += 20
        elif exercise >= 30:
            score += 15
        elif exercise >= 15:
            score += 10

        # Steps (max +15)
        steps = user_data.get('steps_count', 0)
        if steps >= 10000:
            score += 15
        elif steps >= 7000:
            score += 10
        elif steps >= 5000:
            score += 5

        # Water (max +10)
        water = user_data.get('water_intake', 0)
        if water >= 2.5:
            score += 10
        elif water >= 2.0:
            score += 7
        elif water >= 1.5:
            score += 4

        # Stress (max -20 to +10)
        stress = user_data.get('stress_level', 5)
        if stress <= 3:
            score += 10
        elif stress <= 5:
            score += 5
        elif stress >= 8:
            score -= 10

        # Risk factors penalties
        if user_data.get('smoking', False):
            score -= 15
        if user_data.get('alcohol', False):
            score -= 5

        return max(0, min(100, score))


# Global instances
cancer_ai = CancerPredictionAI()
health_calculator = HealthScoreCalculator()