import pandas as pd
from sklearn.model_selection import train_test_split

df = pd.read_csv("healthcare_dataset.csv")

# Example features
features = ["sleep_hours", "steps_count", "active_minutes", "calories", "water_intake"]
target = "health_risk"  # 0 = low, 1 = medium, 2 = high

# Clean
df = df.dropna(subset=features + [target])
for col in features:
    if df[col].dtype == "object":
        df[col] = df[col].astype(float)  # or encode

X = df[features]
y = df[target].astype(int)

X_train, X_rest, y_train, y_rest = train_test_split(X, y, test_size=0.3, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_rest, y_rest, test_size=0.5, random_state=42)
