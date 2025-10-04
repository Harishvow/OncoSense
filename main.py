from fastapi import FastAPI, Form, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import os, json, time, re
import numpy as np
from PIL import Image
import pytesseract

# ✅ Import models & DB session
from database import get_db, Admin, PatientProfile, DailyCheckIn, Alert, Prescription

# ----------------------
# FastAPI App
# ----------------------
app = FastAPI(title="OncoSense API", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow Flutter app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------
# Patient Login
# ----------------------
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
    return {"success": False, "message": "Patient ID not found"}

# ----------------------
# Save Patient Profile
# ----------------------
@app.post("/patient/profile/save/{patient_id}")
async def save_profile(patient_id: str,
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
                       db: Session = Depends(get_db)):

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
    return {"success": True, "message": "Profile saved successfully ✅"}

# ----------------------
# AI Logic (Symptom-based Risk Detection)
# ----------------------
def evaluate_checkin_and_flag(checkin: DailyCheckIn):
    """Analyze symptoms & return (risk_score, reason, alert_flag)"""
    if checkin.pain_level and checkin.pain_level >= 8:
        return 0.95, "Severe pain reported", 2
    if checkin.pain_level and checkin.pain_level >= 6 and (checkin.exercise_done.lower() == "no" or checkin.sleep_hours <= 4):
        return 0.80, "High pain + poor rest or no exercise", 2

    # simple weighted risk formula
    risk = (checkin.pain_level or 0) / 10 * 0.6 \
           + ((5 - (checkin.sleep_hours or 5)) / 5) * 0.3 \
           + (checkin.fatigue_level or 0) / 10 * 0.1

    alert_flag = 1 if risk > 0.45 else 0
    reason = "Anomalous symptom pattern" if alert_flag else "No concerning change"
    return risk, reason, alert_flag


def invisible_guardian_message(alert_flag: int, reason: str):
    """Friendly response to patient (invisible guardian tone)"""
    if alert_flag == 0:
        return "You're doing well today 💙 — keep it up!"
    if alert_flag == 1:
        return f"We noticed some changes: {reason}. Please rest & stay hydrated 🌿"
    return f"Immediate action required 🚨: {reason}. Your doctor has been alerted."

# ----------------------
# Daily Check-in Endpoint
# ----------------------
@app.post("/patient/checkin/{patient_id}")
async def patient_checkin(patient_id: str,
                          mood_score: int = Form(...),
                          exercise_done: str = Form(...),
                          sleep_hours: int = Form(...),
                          pain_level: int = Form(...),
                          fatigue_level: int = Form(0),
                          appetite: str = Form(""),
                          db: Session = Depends(get_db)):

    chk = DailyCheckIn(
        patient_id=patient_id,
        date=datetime.utcnow().isoformat(),
        pain_level=pain_level,
        fatigue_level=fatigue_level,
        appetite=appetite,
        sleep_hours=sleep_hours,
        exercise_done=exercise_done
    )
    db.add(chk)
    db.commit()
    db.refresh(chk)

    # 🧠 AI risk evaluation
    risk, reason, alert_flag = evaluate_checkin_and_flag(chk)
    chk.risk_score = int(risk * 100)
    chk.alert_flag = alert_flag
    db.commit()

    # 🚨 Create alert if risky
    if alert_flag > 0:
        alert = Alert(
            patient_id=patient_id,
            risk_level="High" if alert_flag == 2 else "Medium",
            reason=reason,
            status="Pending"
        )
        db.add(alert)
        db.commit()

    msg = invisible_guardian_message(alert_flag, reason)
    return {
        "success": True,
        "risk_score": chk.risk_score,
        "alert_flag": chk.alert_flag,
        "message": msg
    }

# ----------------------
# Prescription Upload (OCR)
# ----------------------
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/prescription/upload/{patient_id}")
async def upload_prescription(patient_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    filename = f"{patient_id}_{int(time.time())}_{file.filename}"
    path = os.path.join(UPLOAD_DIR, filename)

    with open(path, "wb") as f:
        f.write(contents)

    text = ""
    try:
        img = Image.open(path)
        text = pytesseract.image_to_string(img, lang="eng")
    except Exception:
        text = "OCR processing failed"

    meds = re.findall(r"[A-Za-z]{3,20}\s*\d{0,4}mg", text)
    meds = list(dict.fromkeys(meds))[:15]

    pres = Prescription(
        patient_id=patient_id,
        uploaded_at=datetime.utcnow().isoformat(),
        filename=filename,
        text=text,
        structured=json.dumps({"medicines": meds})
    )
    db.add(pres)
    db.commit()

    return {"success": True, "detected_medicines": meds, "filename": filename}

# ----------------------
# Dashboard Summary
# ----------------------
@app.get("/patient/dashboard/{patient_id}")
def get_dashboard(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not patient:
        return {"success": False, "message": "Patient not found"}

    profile = db.query(PatientProfile).filter(PatientProfile.patient_id == patient_id).first()
    last_checkin = db.query(DailyCheckIn).filter(
        DailyCheckIn.patient_id == patient_id
    ).order_by(DailyCheckIn.id.desc()).first()

    # AI risk classification for dashboard color indicator
    ai_risk = "Low"
    reason = "Stable"
    if last_checkin:
        if last_checkin.alert_flag == 2:
            ai_risk = "High"; reason = "Critical alert triggered"
        elif last_checkin.alert_flag == 1:
            ai_risk = "Medium"; reason = "Moderate health fluctuation"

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
        "last_checkin": {
            "pain_level": last_checkin.pain_level if last_checkin else None,
            "fatigue_level": last_checkin.fatigue_level if last_checkin else None,
            "appetite": last_checkin.appetite if last_checkin else None,
            "sleep_hours": last_checkin.sleep_hours if last_checkin else None,
            "exercise_done": last_checkin.exercise_done if last_checkin else None,
        } if last_checkin else None,
        "ai_risk": {"risk_level": ai_risk, "reason": reason}
    }
