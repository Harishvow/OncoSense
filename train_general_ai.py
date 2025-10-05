# train_general_ai.py
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score


import os
os.makedirs("models", exist_ok=True)

# Load dataset
df = pd.read_csv("healthcare_dataset.csv")

# Define features and target
features = ["SleepHours", "Steps", "ActivityTime", "CaloriesBurned", "WaterIntake"]
target = "Risk"

# Clean data
df = df.dropna(subset=features + [target])
for col in features:
    df[col] = df[col].astype(float)

X = df[features]
y = df[target].astype(int)

# Split into training and validation sets
X_train, X_rest, y_train, y_rest = train_test_split(X, y, test_size=0.3, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_rest, y_rest, test_size=0.5, random_state=42)

# Train Random Forest model
model = RandomForestClassifier(n_estimators=300, random_state=42)
model.fit(X_train, y_train)

# Validate
preds = model.predict(X_val)
print(f"✅ Validation Accuracy: {accuracy_score(y_val, preds)*100:.2f}%")

# Save model
joblib.dump(model, "models/general_health_model.pkl")
print("🎯 Model saved to models/general_health_model.pkl")
