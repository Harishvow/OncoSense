from fastapi import FastAPI, Form, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import os
import time
import re
import json
from PIL import Image
import pytesseract

from database import get_db, Admin, PatientProfile, DailyCheckIn, Alert, Prescription
from ai_models import risk_ai
from ai_assistant import ai_assistant  # 🧠 Your new AI assistant

app = FastAPI(title="OncoSense API", version="2.0")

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
# PATIENT LOGIN
# ============================================================
@app.post("/patient/login")
async def patient_login(patient_id: str = Form(...), db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if patient:
        return {
            "success": True,
            "patient_id": patient.patient_id,
            "name": patient.name,
            "gender": patient.gender,
            "age": patient.age,
            "cancer_type": patient.cancer_type,
            "cancer_stage": patient.cancer_stage,
            "speciality": patient.speciality
        }
    return {"success": False, "message": "❌ Patient ID not found"}


# ============================================================
# SAVE PATIENT PROFILE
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


# ============================================================
# DAILY CHECK-IN (AI + Assistant Integrated)
# ============================================================
# ============================================================
# DAILY CHECK-IN
# ============================================================
@app.post("/patient/checkin/{patient_id}")
async def patient_checkin(patient_id: str,
                          mood_score: int = Form(...),
                          exercise_done: str = Form(...),
                          sleep_hours: int = Form(...),
                          pain_level: int = Form(...),
                          fatigue_level: int = Form(0),
                          headache_level: int = Form(0),
                          vision_issue: str = Form("no"),
                          dizziness: str = Form("no"),
                          appetite: str = Form(""),
                          db: Session = Depends(get_db)):

    # Get patient info
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    cancer_type = patient.cancer_type if patient else "general"

    # 🧠 Step 1: AI risk calculation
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

    # 🧠 Step 2: Get last check-in record
    last_checkin = db.query(DailyCheckIn).filter(
        DailyCheckIn.patient_id == patient_id
    ).order_by(DailyCheckIn.id.desc()).first()

    # 🧮 Step 3: Calculate consecutive high-risk days
    consecutive_high = 0
    if last_checkin:
        if last_checkin.risk_score >= 70 and risk_result['risk_score'] >= 70:
            consecutive_high = last_checkin.consecutive_high_days + 1
        elif risk_result['risk_score'] >= 70:
            consecutive_high = 1
        else:
            consecutive_high = 0
    else:
        if risk_result['risk_score'] >= 70:
            consecutive_high = 1

    # 🧠 Step 4: Save check-in data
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
        risk_score=risk_result['risk_score'],
        alert_flag=risk_result['alert_flag'],
        consecutive_high_days=consecutive_high
    )
    db.add(checkin)
    db.commit()

    # 🧠 Step 5: Only alert after 7 consecutive high-risk days
    should_alert = (risk_result['alert_flag'] == 2 and consecutive_high >= 7)

    if should_alert:
        alert = Alert(
            patient_id=patient_id,
            risk_level="High",
            reason=f"🚨 {patient.name} has been in high-risk condition for {consecutive_high} consecutive days. Immediate medical review recommended.",
            status="Pending",
            created_at=datetime.utcnow().isoformat()
        )
        db.add(alert)
        db.commit()

    # 🧠 Step 6: Adaptive message for patient
    if risk_result['alert_flag'] == 0:
        message = "✅ You’re doing well! Keep following your treatment plan."
    elif risk_result['alert_flag'] == 1:
        message = f"⚠️ Moderate symptoms: {risk_result['reason']}. Stay cautious and rest."
    else:
        if should_alert:
            message = "🚨 High risk detected for 7 days in a row! Your doctor has been notified."
        else:
            message = f"⚠️ High symptoms today ({consecutive_high}/7). Monitoring your pattern — no alert sent yet."

    return {
        "success": True,
        "risk_score": risk_result['risk_score'],
        "alert_flag": risk_result['alert_flag'],
        "consecutive_high_days": consecutive_high,
        "message": message
    }

# ============================================================
# PRESCRIPTION UPLOAD (OCR + AI Integration)
# ============================================================
@app.post("/prescription/upload/{patient_id}")
async def upload_prescription(patient_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    filename = f"{patient_id}_{int(time.time())}_{file.filename}"
    path = os.path.join(UPLOAD_DIR, filename)

    with open(path, "wb") as f:
        f.write(contents)

    # 🧾 OCR Process
    try:
        img = Image.open(path)
        text = pytesseract.image_to_string(img, lang="eng")
    except Exception as e:
        text = f"OCR processing failed: {str(e)}"

    # 💊 Extract medicine names using Regex
    medicines = re.findall(r"[A-Za-z]{3,20}\s*\d{0,4}mg", text)
    medicines = list(dict.fromkeys(medicines))[:15]

    # 💾 Save to database
    prescription = Prescription(
        patient_id=patient_id,
        uploaded_at=datetime.utcnow().isoformat(),
        filename=filename,
        text=text,
        structured=json.dumps({"medicines": medicines})
    )
    db.add(prescription)
    db.commit()

    return {
        "success": True,
        "detected_medicines": medicines,
        "filename": filename
    }


# ============================================================
# DASHBOARD (with AI Summary)
# ============================================================
@app.get("/patient/dashboard/{patient_id}")
def get_dashboard(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not patient:
        return {"success": False, "message": "Patient not found"}

    profile = db.query(PatientProfile).filter(PatientProfile.patient_id == patient_id).first()

    last_checkin = (
        db.query(DailyCheckIn)
        .filter(DailyCheckIn.patient_id == patient_id)
        .order_by(DailyCheckIn.id.desc())
        .first()
    )

    recent_checkins = (
        db.query(DailyCheckIn)
        .filter(DailyCheckIn.patient_id == patient_id)
        .order_by(DailyCheckIn.id.desc())
        .limit(7)
        .all()
    )

    # 🧠 AI Risk Summary for Dashboard
    ai_risk = "Low"
    reason = "Stable condition"
    if last_checkin:
        if last_checkin.alert_flag == 2:
            ai_risk = "High"
            reason = "Critical alert triggered by AI model"
        elif last_checkin.alert_flag == 1:
            ai_risk = "Medium"
            reason = "Moderate health concerns detected"

    # 💬 AI Assistant message for UI
    ai_message = ai_assistant.generate_response(ai_risk)

    return {
        "success": True,
        "patient": {
            "patient_id": patient.patient_id,
            "name": patient.name,
            "gender": patient.gender,
            "age": patient.age,
            "cancer_type": patient.cancer_type,
            "cancer_stage": patient.cancer_stage,
            "speciality": patient.speciality,
        },
        "profile_completed": bool(profile and profile.profile_completed == 1),
        "recent_checkins": [
            {
                "date": chk.date,
                "pain_level": chk.pain_level,
                "fatigue_level": chk.fatigue_level,
                "appetite": chk.appetite,
                "sleep_hours": chk.sleep_hours,
                "exercise_done": chk.exercise_done,
                "headache_level": chk.headache_level,
                "vision_issue": chk.vision_issue,
                "dizziness": chk.dizziness,
                "risk_score": chk.risk_score,
                "alert_flag": chk.alert_flag,
            }
            for chk in recent_checkins
        ],
        "last_checkin": {
            "date": last_checkin.date,
            "pain_level": last_checkin.pain_level,
            "fatigue_level": last_checkin.fatigue_level,
            "appetite": last_checkin.appetite,
            "sleep_hours": last_checkin.sleep_hours,
            "exercise_done": last_checkin.exercise_done,
            "headache_level": last_checkin.headache_level,
            "vision_issue": last_checkin.vision_issue,
            "dizziness": last_checkin.dizziness,
            "risk_score": last_checkin.risk_score,
            "alert_flag": last_checkin.alert_flag,
        } if last_checkin else None,
        "ai_risk": {
            "risk_level": ai_risk,
            "reason": reason,
            "message": ai_message
        },
    }


# ============================================================
# HEALTH CHECK
# ============================================================
@app.get("/")
def read_root():
    return {
        "message": "✅ OncoSense API is running with AI Assistant",
        "version": "2.0",
        "endpoints": [
            "/patient/login",
            "/patient/profile/save/{patient_id}",
            "/patient/checkin/{patient_id}",
            "/prescription/upload/{patient_id}",
            "/patient/dashboard/{patient_id}"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
