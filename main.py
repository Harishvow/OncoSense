# main.py
from fastapi import FastAPI, Form, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import os, time, re, json
from PIL import Image
import pytesseract

# Import AI models
from ai_models import risk_ai  # Cancer-specific model
from ai_models_general import GeneralHealthAI  # Non-cancer general model
from ai_assistant import ai_assistant
from database import (
    get_db,
    Admin,
    PatientProfile,
    DailyCheckIn,
    Alert,
    Prescription,
    GeneralPatient,
    GeneralCheckIn
)



# Initialize AI models
general_ai = GeneralHealthAI()

app = FastAPI(title="OncoSense + FitLife API", version="3.0")

# ============================================================
# CONFIGURATION
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ============================================================
# 1️⃣ CANCER PATIENT LOGIN
# ============================================================
@app.post("/patient/login")
async def patient_login(patient_id: str = Form(...), db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not patient:
        return {"success": False, "message": "❌ Patient ID not found"}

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


# ============================================================
# 2️⃣ SAVE CANCER PATIENT PROFILE
# ============================================================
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
    db: Session = Depends(get_db)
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
@app.post("/general/register")
async def register_general_user(
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    contact: str = Form(...),
    db: Session = Depends(get_db)
):
    new_user = Admin(
        patient_id=f"GEN-{int(time.time())}",
        name=name,
        gender=gender,
        age=age,
        cancer_type="General Health",
        cancer_stage="N/A",
        speciality="General Wellness"
    )
    db.add(new_user)
    db.commit()
    return {"success": True, "message": "General user registered successfully"}


# ============================================================
# 3️⃣ CANCER PATIENT DAILY CHECK-IN (with 7-day alert logic)
# ============================================================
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
    db: Session = Depends(get_db)
):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    cancer_type = patient.cancer_type if patient else "general"

    # 🧠 Step 1: AI Risk Calculation
    risk_result = risk_ai.calculate_risk(
        pain_level=pain_level,
        fatigue_level=fatigue_level,
        sleep_hours=sleep_hours,
        cancer_type=cancer_type,
        headache_level=headache_level,
        vision_issue=vision_issue,
        dizziness=dizziness,
        exercise_done=exercise_done
    )

    # 🧮 Step 2: Consecutive High-Risk Calculation
    last_checkin = db.query(DailyCheckIn).filter(
        DailyCheckIn.patient_id == patient_id
    ).order_by(DailyCheckIn.id.desc()).first()

    consecutive_high = 0
    if last_checkin:
        if last_checkin.risk_score >= 70 and risk_result["risk_score"] >= 70:
            consecutive_high = getattr(last_checkin, "consecutive_high_days", 0) + 1
        elif risk_result["risk_score"] >= 70:
            consecutive_high = 1
    elif risk_result["risk_score"] >= 70:
        consecutive_high = 1

    # 🧾 Step 3: Save Check-in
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
        consecutive_high_days=consecutive_high
    )
    db.add(checkin)
    db.commit()

    # ⚠️ Step 4: Only Alert After 7 Consecutive High-Risk Days
    should_alert = risk_result["alert_flag"] == 2 and consecutive_high >= 7
    if should_alert:
        alert = Alert(
            patient_id=patient_id,
            risk_level="High",
            reason=f"🚨 {patient.name} has been in high-risk condition for {consecutive_high} consecutive days.",
            status="Pending",
            created_at=datetime.utcnow().isoformat()
        )
        db.add(alert)
        db.commit()

    # 💬 Step 5: Generate Patient Message
    if risk_result["alert_flag"] == 0:
        message = "✅ You’re doing well! Keep following your treatment plan."
    elif risk_result["alert_flag"] == 1:
        message = f"⚠️ Moderate symptoms: {risk_result['reason']}. Rest well."
    else:
        message = (
            "🚨 High risk detected for 7 days! Doctor alerted."
            if should_alert
            else f"⚠️ High symptoms today ({consecutive_high}/7). Monitoring closely."
        )

    return {
        "success": True,
        "risk_score": risk_result["risk_score"],
        "alert_flag": risk_result["alert_flag"],
        "consecutive_high_days": consecutive_high,
        "message": message
    }


# ============================================================
# 4️⃣ GENERAL PATIENT CHECK-IN (Non-Cancer)
# ============================================================
@app.post("/general/checkin/{patient_id}")
async def general_checkin(
    patient_id: int,
    sleep_hours: float = Form(...),
    steps_count: int = Form(...),
    active_minutes: int = Form(...),
    calories: float = Form(...),
    water_intake: float = Form(...),
    db: Session = Depends(get_db)
):
    # Prepare features
    features = {
        "sleep_hours": sleep_hours,
        "steps_count": steps_count,
        "active_minutes": active_minutes,
        "calories": calories,
        "water_intake": water_intake
    }

    # Predict with AI model
    result = general_ai.predict(features)

    # Safely extract values
    risk_score = float(result.get("risk_score", 0))
    risk_label = result.get("risk_label", "Unknown")
    recommendation = result.get("recommendation", "No suggestion")

    # Store in DB
    record = GeneralCheckIn(
        patient_id=patient_id,
        sleep_hours=sleep_hours,
        steps_count=steps_count,
        active_minutes=active_minutes,
        calories=calories,
        water_intake=water_intake,
        risk_score=risk_score,
        risk_label=risk_label,
    )
    db.add(record)
    db.commit()

    return {
        "success": True,
        "risk_score": risk_score,
        "risk_label": risk_label,
        "recommendation": recommendation
    }

# ============================================================
# 5️⃣ PRESCRIPTION UPLOAD (OCR)
# ============================================================
@app.post("/prescription/upload/{patient_id}")
async def upload_prescription(patient_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    filename = f"{patient_id}_{int(time.time())}_{file.filename}"
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(contents)

    try:
        img = Image.open(path)
        text = pytesseract.image_to_string(img, lang="eng")
    except Exception as e:
        text = f"OCR failed: {str(e)}"

    medicines = re.findall(r"[A-Za-z]{3,20}\s*\d{0,4}mg", text)
    medicines = list(dict.fromkeys(medicines))[:15]

    prescription = Prescription(
        patient_id=patient_id,
        uploaded_at=datetime.utcnow().isoformat(),
        filename=filename,
        text=text,
        structured=json.dumps({"medicines": medicines})
    )
    db.add(prescription)
    db.commit()

    return {"success": True, "detected_medicines": medicines, "filename": filename}


# ============================================================
# 6️⃣ DASHBOARD (AI Summary + Assistant)
# ============================================================
@app.get("/patient/dashboard/{patient_id}")
def get_dashboard(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not patient:
        return {"success": False, "message": "Patient not found"}

    last_checkin = db.query(DailyCheckIn).filter(DailyCheckIn.patient_id == patient_id).order_by(DailyCheckIn.id.desc()).first()
    recent_checkins = db.query(DailyCheckIn).filter(DailyCheckIn.patient_id == patient_id).order_by(DailyCheckIn.id.desc()).limit(7).all()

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
            "patient_id": patient.patient_id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "cancer_type": patient.cancer_type,
        },
        "recent_checkins": [
            {
                "date": c.date,
                "risk_score": c.risk_score,
                "alert_flag": c.alert_flag
            } for c in recent_checkins
        ],
        "ai_risk": {"risk_level": ai_risk, "reason": reason, "message": ai_message},
    }


# ============================================================
# 7️⃣ HEALTH CHECK
# ============================================================
@app.get("/")
def root():
    return {
        "message": "✅ Unified OncoSense + FitLife AI System Running",
        "version": "3.0",
        "endpoints": [
            "/patient/login",
            "/patient/profile/save/{patient_id}",
            "/patient/checkin/{patient_id}",
            "/general/checkin",
            "/prescription/upload/{patient_id}",
            "/patient/dashboard/{patient_id}"
        ]
    }


# ============================================================
# ENTRY POINT
# ============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
