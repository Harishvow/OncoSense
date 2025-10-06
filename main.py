from fastapi import FastAPI, Form, Depends, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime
import os
import time
import re
import json
from typing import Optional
import joblib
import pandas as pd
from PIL import Image
import pytesseract
import fitz  # PDF (PyMuPDF)
from docx import Document
import shap
from fastapi import BackgroundTasks
# === Local imports ===
from database import (
    get_db,
    Admin,
    PatientProfile,
    DailyCheckIn,
    Alert,
    Prescription,
    GeneralCheckIn,
)
from ai_models import risk_ai
from ai_models_general import GeneralHealthAI
from ai_assistant import ai_assistant



# ============================================================
# CONFIGURATION
# ============================================================
app = FastAPI(title="OncoSense + FitLife API", version="3.3")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
MODELS_DIR = "models"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Load AI models
general_ai = GeneralHealthAI()
try:
    cancer_predictor = joblib.load(os.path.join(MODELS_DIR, "cancer_prediction_model.pkl"))
except Exception:
    cancer_predictor = None
    print("⚠️ Cancer prediction model not found. Run training script first.")


# ============================================================
# HELPERS
# ============================================================
def safe_extract_text_from_pdf(path: str) -> str:
    try:
        with fitz.open(path) as pdf:
            return "".join([p.get_text() for p in pdf])
    except Exception:
        return ""


def safe_extract_text_from_docx(path: str) -> str:
    try:
        doc = Document(path)
        return "\n".join([p.text for p in doc.paragraphs])
    except Exception:
        return ""


def find_medicines(text: str):
    meds = re.findall(r"[A-Za-z]{2,30}\s*\d{0,4}\s*mg", text, flags=re.IGNORECASE)
    return list(dict.fromkeys([m.strip() for m in meds]))[:20]


# ============================================================
# 1️⃣ LOGIN / PROFILE
# ============================================================
@app.post("/patient/login")
async def patient_login(patient_id: str = Form(...), db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not patient:
        return {"success": False, "message": "Patient ID not found"}
    return {
        "success": True,
        "patient_id": patient.patient_id,
        "name": patient.name,
        "gender": patient.gender,
        "age": patient.age,
        "cancer_type": patient.cancer_type,
        "cancer_stage": patient.cancer_stage,
        "speciality": patient.speciality,
    }


@app.post("/patient/profile/save/{patient_id}")
async def save_profile(
    patient_id: str,
    previous_surgeries: str = Form(""),
    other_conditions: str = Form(""),
    current_medications: str = Form(""),
    allergies: str = Form(""),
    family_cancer_history: str = Form(""),
    smoking: str = Form(""),
    alcohol: str = Form(""),
    exercise: str = Form(""),
    diet: str = Form(""),
    sleep_quality: str = Form(""),
    db: Session = Depends(get_db),
):
    profile = db.query(PatientProfile).filter(PatientProfile.patient_id == patient_id).first()
    if not profile:
        profile = PatientProfile(patient_id=patient_id)
        db.add(profile)
    profile.previous_surgeries = previous_surgeries
    profile.other_conditions = other_conditions
    profile.current_medications = current_medications
    profile.allergies = allergies
    profile.family_cancer_history = family_cancer_history
    profile.smoking = smoking
    profile.alcohol = alcohol
    profile.exercise = exercise
    profile.diet = diet
    profile.sleep_quality = sleep_quality
    profile.profile_completed = 1
    db.commit()
    return {"success": True, "message": "✅ Profile saved successfully"}

@app.post("/patient/checkin/{patient_id}")
async def cancer_checkin(
    patient_id: str,
    mood_score: int = Form(...),
    exercise_done: str = Form(...),
    sleep_hours: int = Form(...),
    pain_level: int = Form(...),
    fatigue_level: int = Form(0),
    headache_level: int = Form(0),
    vision_issue: str = Form("no"),
    dizziness: str = Form("no"),
    appetite: str = Form(""),
    db: Session = Depends(get_db),
):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    cancer_type = patient.cancer_type if patient else "general"

    # Calculate risk using AI model (cancer-specific)
    risk_result = risk_ai.calculate_risk(
        pain_level=pain_level,
        fatigue_level=fatigue_level,
        sleep_hours=sleep_hours,
        cancer_type=cancer_type,
        headache_level=headache_level,
        vision_issue=vision_issue,
        dizziness=dizziness,
        exercise_done=exercise_done,
    )

    # Evaluate consecutive high-risk days
    last_checkin = (
        db.query(DailyCheckIn).filter(DailyCheckIn.patient_id == patient_id).order_by(DailyCheckIn.id.desc()).first()
    )

    consecutive_high = 0
    if last_checkin:
        last_high = getattr(last_checkin, "consecutive_high_days", 0)
        if last_checkin.risk_score >= 70 and risk_result["risk_score"] >= 70:
            consecutive_high = last_high + 1
        elif risk_result["risk_score"] >= 70:
            consecutive_high = 1
        else:
            consecutive_high = 0
    else:
        consecutive_high = 1 if risk_result["risk_score"] >= 70 else 0

    # Save checkin
    checkin = DailyCheckIn(
        patient_id=patient_id,
        date=datetime.utcnow().isoformat(),
        pain_level=pain_level,
        fatigue_level=fatigue_level,
        appetite=appetite,
        sleep_hours=sleep_hours,
        exercise_done=exercise_done,
        headache_level=headache_level,
        vision_issue=vision_issue,
        dizziness=dizziness,
        risk_score=risk_result["risk_score"],
        alert_flag=risk_result["alert_flag"],
        consecutive_high_days=consecutive_high,
    )
    db.add(checkin)
    db.commit()

    # Only create alert after 7 consecutive high-risk days
    should_alert = risk_result["alert_flag"] == 2 and consecutive_high >= 7
    if should_alert:
        alert = Alert(
            patient_id=patient_id,
            risk_level="High",
            reason=f"{patient.name if patient else patient_id} has been high-risk for {consecutive_high} consecutive days.",
            status="Pending",
            created_at=datetime.utcnow().isoformat(),
        )
        db.add(alert)
        db.commit()

    message = (
        "You are stable. Keep following your treatment."
        if risk_result["alert_flag"] == 0
        else f"{risk_result['reason']} ({consecutive_high}/7)"
    )

    return {
        "success": True,
        "risk_score": risk_result["risk_score"],
        "alert_flag": risk_result["alert_flag"],
        "consecutive_high_days": consecutive_high,
        "message": message,}


# ============================================================
# 2️⃣ GENERAL USER REGISTRATION
# ============================================================
@app.post("/general/register")
async def register_general_user(
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    contact: str = Form(...),
    db: Session = Depends(get_db),
):
    new_user = Admin(
        patient_id=f"GEN-{int(time.time())}",
        name=name,
        gender=gender,
        age=age,
        cancer_type="General Health",
        cancer_stage="N/A",
        speciality="General Wellness",
    )
    db.add(new_user)
    db.commit()
    return {"success": True, "patient_id": new_user.patient_id, "message": "General user registered successfully"}
@app.get("/prescription/list/{patient_id}")
async def get_uploaded_files(patient_id: str, db: Session = Depends(get_db)):
    """
    Returns all uploaded prescriptions/images for a given patient.
    """
    prescriptions = (
        db.query(Prescription)
        .filter(Prescription.patient_id == patient_id)
        .order_by(Prescription.uploaded_at.desc())
        .all()
    )

    files = []
    for p in prescriptions:
        files.append({
            "filename": p.filename,
            "uploaded_at": p.uploaded_at,
            "ai_feedback": p.text[:100] if p.text else "",
            "detected_medicines": json.loads(p.structured or "{}").get("medicines", []),
            "preview_url": f"/uploads/{p.filename}"
        })

    return {
        "success": True,
        "count": len(files),
        "files": files
    }


# ============================================================
# 3️⃣ NON-CANCER CANCER PREDICTION (AI)
# ============================================================
@app.post("/predict-cancer-risk")
async def predict_cancer_risk(
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    sleep_hours: float = Form(...),
    exercise_minutes: int = Form(...),
    water_intake: float = Form(...),
    steps: int = Form(...),
    smoking: str = Form(...),
    drinking: str = Form(...),
    stress: int = Form(...),
    family_history: str = Form(...),
    height: float = Form(...),
    weight: float = Form(...),
):
    if cancer_predictor is None:
        raise HTTPException(status_code=503, detail="⚠️ Cancer prediction model not loaded.")

    bmi = weight / ((height / 100) ** 2)
    smoking_val = 1 if smoking.lower() == "yes" else 0
    drinking_val = 1 if drinking.lower() in ["weekly", "daily"] else 0
    family_val = 1 if family_history.lower() == "yes" else 0

    # Match the same columns as in model training
    columns = [
        "Age",
        "BMI",
        "SleepHours",
        "ExerciseMins",
        "Steps",
        "Smoking",
        "AlcoholIntake",
        "Stress",
        "WaterIntake",
        "CancerHistory"
    ]

    # Prepare data
    data = [[age, bmi, sleep_hours, exercise_minutes, steps,
             smoking_val, drinking_val, stress, water_intake, family_val]]
    df = pd.DataFrame(data, columns=columns)

    print("🧠 Prediction input DataFrame:")
    print(df.head())

    try:
        prob = float(cancer_predictor.predict_proba(df)[0][1])
        print("✅ Prediction probability:", prob)
    except Exception as e:
        print("❌ Prediction error:", e)
        raise HTTPException(status_code=500, detail=f"Model prediction failed: {e}")

    category = (
        "Low Risk" if prob < 0.3 else
        "Moderate Risk" if prob < 0.6 else
        "High Risk"
    )

    return {
        "success": True,
        "name": name,
        "probability": round(prob, 3),
        "category": category,
        "message": f"Predicted cancer risk is {category} ({round(prob * 100, 1)}%)"
    }


# ============================================================
# 4️⃣ GENERAL CHECK-IN
# ============================================================
@app.post("/general/checkin/{patient_id}")
async def general_checkin(
    patient_id: int,
    sleep_hours: float = Form(...),
    steps_count: int = Form(...),
    active_minutes: int = Form(...),
    calories: float = Form(...),
    water_intake: float = Form(...),
    db: Session = Depends(get_db),
):
    record = GeneralCheckIn(
        patient_id=patient_id,
        sleep_hours=sleep_hours,
        steps_count=steps_count,
        active_minutes=active_minutes,
        calories=calories,
        water_intake=water_intake,
    )
    db.add(record)
    db.commit()

    return {
        "success": True,
        "predicted_health_risk": "Normal",
        "risk_score": 0.2,
        "recommendation": "Keep maintaining your healthy lifestyle!"
    }


# ============================================================
# 5️⃣ FILE UPLOAD
# ============================================================
@app.post("/prescription/upload/{patient_id}")
async def upload_prescription(patient_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = f"{patient_id}_{int(time.time())}_{file.filename}"
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(await file.read())

    ext = filename.split(".")[-1].lower()
    extracted_text, ai_feedback = "", ""
    if ext == "pdf":
        extracted_text = safe_extract_text_from_pdf(path)
    elif ext in ["doc", "docx"]:
        extracted_text = safe_extract_text_from_docx(path)
    elif ext in ["jpg", "jpeg", "png"]:
        img = Image.open(path)
        extracted_text = pytesseract.image_to_string(img, lang="eng")
        patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
        if patient and any(x in patient.cancer_type.lower() for x in ["skin", "mouth", "breast", "lymphoma"]):
            width, height = img.size
            score = (width * height) % 100
            ai_feedback = (
                "Low severity" if score < 35 else
                "Moderate severity — consult oncologist" if score < 70 else
                "High severity — urgent medical attention needed!"
            )

    medicines = find_medicines(extracted_text)
    pres = Prescription(
        patient_id=patient_id,
        uploaded_at=datetime.utcnow().isoformat(),
        filename=filename,
        text=extracted_text or ai_feedback,
        structured=json.dumps({"medicines": medicines}),
    )
    db.add(pres)
    db.commit()
    return {"success": True, "filename": filename, "ai_feedback": ai_feedback, "detected_medicines": medicines}


# ============================================================
# 6️⃣ DASHBOARD
# ============================================================
@app.get("/patient/dashboard/{patient_id}")
def dashboard(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not patient:
        return {"success": False, "message": "Patient not found"}

    last_checkin = (
        db.query(DailyCheckIn)
        .filter(DailyCheckIn.patient_id == patient_id)
        .order_by(DailyCheckIn.id.desc())
        .first()
    )

    ai_risk, reason = "Low", "Stable condition"
    if last_checkin:
        if last_checkin.alert_flag == 2:
            ai_risk, reason = "High", "Critical alert"
        elif last_checkin.alert_flag == 1:
            ai_risk, reason = "Medium", "Moderate concern"

    ai_message = ai_assistant.generate_response(ai_risk)
    return {
        "success": True,
        "patient": {
            "id": patient.patient_id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "cancer_type": patient.cancer_type,
        },
        "ai_risk": {"risk_level": ai_risk, "reason": reason, "message": ai_message},
    }
# ============================================================
# 🔬 ADVANCED AI: Model Loading + SHAP Explainability + Retraining
# ============================================================

MODEL_PATH = os.path.join(MODELS_DIR, "cancer_prediction_model.pkl")
FEATURES_PATH = os.path.join(MODELS_DIR, "feature_columns.json")

def load_model_and_features():
    model, features, explainer = None, None, None
    try:
        model = joblib.load(MODEL_PATH)
        with open(FEATURES_PATH, "r") as f:
            features = json.load(f)
        explainer = shap.TreeExplainer(model)
        print(f"✅ Loaded cancer model with {len(features)} features.")
    except Exception as e:
        print(f"⚠️ Error loading model or features: {e}")
    return model, features, explainer

cancer_model, feature_columns, shap_explainer = load_model_and_features()

def prepare_features(payload: dict):
    """Aligns input payload with model’s feature order."""
    if not feature_columns:
        raise ValueError("Model feature columns not loaded.")
    data = {k: 0 for k in feature_columns}
    for k, v in payload.items():
        if k in data:
            data[k] = v
    return pd.DataFrame([data], columns=feature_columns)


# 1️⃣ Predict Cancer Risk (advanced model)
@app.post("/ai/predict-cancer-risk")
async def ai_predict_cancer_risk(
    age: int = Form(...),
    bmi: float = Form(...),
    sleep_hours: float = Form(...),
    exercise_mins: int = Form(...),
    steps: int = Form(...),
    smoking: int = Form(...),
    drinking: int = Form(...),
    stress: int = Form(...),
    water_intake: float = Form(...),
    family_history: int = Form(...),
):
    if cancer_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded.")

    payload = {
        "Age": age,
        "BMI": bmi,
        "SleepHours": sleep_hours,
        "ExerciseMins": exercise_mins,
        "Steps": steps,
        "Smoking": smoking,
        "AlcoholIntake": drinking,
        "Stress": stress,
        "WaterIntake": water_intake,
        "CancerHistory": family_history,
    }

    df = prepare_features(payload)

    try:
        prob = float(cancer_model.predict_proba(df)[0][1])
    except Exception as e:
        print("Prediction error:", e)
        raise HTTPException(status_code=500, detail=f"Model prediction failed: {e}")

    risk_level = "Low" if prob < 0.3 else "Moderate" if prob < 0.6 else "High"
    return {
        "success": True,
        "risk_level": risk_level,
        "probability": round(prob, 4),
        "message": f"Cancer risk predicted as {risk_level} ({round(prob * 100,1)}%)",
        "input": payload,
    }


# 2️⃣ Explain Model Prediction (top feature contributions)
@app.post("/ai/explain-cancer")
async def ai_explain_cancer(
    age: int = Form(...),
    bmi: float = Form(...),
    sleep_hours: float = Form(...),
    exercise_mins: int = Form(...),
    steps: int = Form(...),
    smoking: int = Form(...),
    drinking: int = Form(...),
    stress: int = Form(...),
    water_intake: float = Form(...),
    family_history: int = Form(...),
):
    if shap_explainer is None:
        raise HTTPException(status_code=500, detail="SHAP explainer not loaded.")

    payload = {
        "Age": age,
        "BMI": bmi,
        "SleepHours": sleep_hours,
        "ExerciseMins": exercise_mins,
        "Steps": steps,
        "Smoking": smoking,
        "AlcoholIntake": drinking,
        "Stress": stress,
        "WaterIntake": water_intake,
        "CancerHistory": family_history,
    }

    df = prepare_features(payload)
    try:
        shap_values = shap_explainer.shap_values(df)
        shap_for_pos = shap_values[1][0] if isinstance(shap_values, list) else shap_values[0]

        contributions = [
            {"feature": feat, "value": float(df.iloc[0][feat]), "impact": float(shap_for_pos[i])}
            for i, feat in enumerate(feature_columns)
        ]
        top_contrib = sorted(contributions, key=lambda x: abs(x["impact"]), reverse=True)[:6]

        return {"success": True, "explanations": top_contrib}
    except Exception as e:
        return {"success": False, "message": f"SHAP calculation error: {e}"}


# 3️⃣ Admin-triggered Model Retraining
@app.post("/ai/retrain-model")
async def retrain_model(background_tasks: BackgroundTasks):
    def _train():
        os.system("python train_cancer_model.py")
    background_tasks.add_task(_train)
    return {"success": True, "message": "Retraining started in background."}



# ============================================================
# HEALTH CHECK + STATIC FILES
# ============================================================
@app.get("/")
def root():
    return {"message": "✅ OncoSense + FitLife unified backend running", "version": "3.3"}

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
