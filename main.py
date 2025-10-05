# main.py
from fastapi import FastAPI, Form, Depends, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import os
import time
import re
import json
from typing import Optional

from PIL import Image
import pytesseract

# PDF and DOCX parsers
import fitz  # PyMuPDF
from docx import Document

# Local imports (make sure these modules exist)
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

# Initialize AI models
general_ai = GeneralHealthAI()

app = FastAPI(title="OncoSense + FitLife API", version="3.1")

# CORS (open for development; restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Upload directory
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ---------------------------
# Helper functions
# ---------------------------
def safe_extract_text_from_pdf(path: str) -> str:
    """Extract text from PDF using PyMuPDF (fitz)."""
    text = ""
    try:
        with fitz.open(path) as pdf:
            for page in pdf:
                text += page.get_text()
    except Exception:
        # If extraction fails, return empty string and let caller handle
        text = ""
    return text


def safe_extract_text_from_docx(path: str) -> str:
    """Extract text from docx."""
    text = ""
    try:
        doc = Document(path)
        text = "\n".join([p.text for p in doc.paragraphs])
    except Exception:
        text = ""
    return text


def find_medicines(text: str):
    """Regex extraction for typical medicine tokens (e.g., Paracetamol 500mg)."""
    meds = re.findall(r"[A-Za-z]{2,30}\s*\d{0,4}\s*mg", text, flags=re.IGNORECASE)
    # remove duplicates, preserve order
    meds = list(dict.fromkeys([m.strip() for m in meds]))
    return meds[:20]


# ---------------------------
# Routes: Authentication & Profile
# ---------------------------
@app.post("/patient/login")
async def patient_login(patient_id: str = Form(...), db: Session = Depends(get_db)):
    """Cancer patient login by patient_id."""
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
    return {"success": True, "message": "Profile saved successfully"}


# ---------------------------
# General (non-cancer) registration
# ---------------------------
@app.post("/general/register")
async def register_general_user(
    name: str = Form(...), age: int = Form(...), gender: str = Form(...), contact: str = Form(...), db: Session = Depends(get_db)
):
    """
    Register a general health user.
    NOTE: This example re-uses Admin table to keep things simple. In real app, use separate model.
    """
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
    return {"success": True, "message": "General user registered successfully", "patient_id": new_user.patient_id}


# ---------------------------
# Cancer patient daily check-in
# ---------------------------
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
        "message": message,
    }


# ---------------------------
# General (non-cancer) check-in
# ---------------------------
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
    features = {
        "sleep_hours": sleep_hours,
        "steps_count": steps_count,
        "active_minutes": active_minutes,
        "calories": calories,
        "water_intake": water_intake,
    }

    result = general_ai.predict(features)

    # Save to DB (GeneralCheckIn should be defined in database.py)
    record = GeneralCheckIn(
        patient_id=patient_id,
        sleep_hours=sleep_hours,
        steps_count=steps_count,
        active_minutes=active_minutes,
        calories=calories,
        water_intake=water_intake,
        risk_score=float(result.get("risk_score", 0)),
        risk_label=result.get("risk_label", "Unknown"),
    )
    db.add(record)
    db.commit()

    return {"success": True, "result": result}


# ---------------------------
# Upload endpoint (prescription or visual cancer image or doc)
# ---------------------------
@app.post("/prescription/upload/{patient_id}")
async def upload_prescription(patient_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Accepts PDF/DOCX/TXT/JPG/PNG and:
      - Extracts text (OCR for images, PyMuPDF for PDFs, python-docx for DOCX)
      - If the patient cancer type is visual (skin, mouth, breast, lymphoma) and an image is uploaded,
        perform placeholder visual analysis (replace with model later).
      - Stores file meta and extracted text into Prescription table.
    """
    contents = await file.read()
    filename = f"{patient_id}_{int(time.time())}_{file.filename}"
    path = os.path.join(UPLOAD_DIR, filename)

    # Save file to disk
    try:
        with open(path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {e}")

    ext = filename.split(".")[-1].lower()
    extracted_text = ""
    ai_feedback = ""

    try:
        if ext == "pdf":
            extracted_text = safe_extract_text_from_pdf(path)
        elif ext in ["docx", "doc"]:
            extracted_text = safe_extract_text_from_docx(path)
        elif ext == "txt":
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                extracted_text = f.read()
        elif ext in ["jpg", "jpeg", "png", "bmp", "tiff"]:
            # OCR text extraction
            try:
                img = Image.open(path)
                extracted_text = pytesseract.image_to_string(img, lang="eng")
            except Exception:
                extracted_text = ""
            # Visual-analysis placeholder
            patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
            cancer_type = (patient.cancer_type or "").lower() if patient else ""
            if any(x in cancer_type for x in ["skin", "mouth", "breast", "lymphoma"]):
                # Placeholder: simple heuristic using image size -> replace with model inference
                try:
                    width, height = img.size
                    score = (width * height) % 100
                    if score < 35:
                        ai_feedback = "Low severity detected. Continue monitoring."
                    elif score < 70:
                        ai_feedback = "Moderate severity — please consult your oncologist soon."
                    else:
                        ai_feedback = "High severity signs detected — please visit your oncologist immediately."
                except Exception:
                    ai_feedback = "Image processed but visual analysis failed."
        else:
            extracted_text = ""
            ai_feedback = f"Unsupported file type: {ext}"
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {e}")

    # Extract medicine list from extracted_text (if any)
    medicines = find_medicines(extracted_text)
    structured = json.dumps({"medicines": medicines})

    # Save record in DB
    pres = Prescription(
        patient_id=patient_id,
        uploaded_at=datetime.utcnow().isoformat(),
        filename=filename,
        text=extracted_text or ai_feedback or "",
        structured=structured,
    )
    db.add(pres)
    db.commit()

    return {
        "success": True,
        "filename": filename,
        "ai_feedback": ai_feedback or "File processed successfully",
        "detected_medicines": medicines,
    }


# ---------------------------
# List uploaded files for patient
# ---------------------------
@app.get("/patient/uploads/{patient_id}")
async def list_uploads(patient_id: str, db: Session = Depends(get_db)):
    files = db.query(Prescription).filter(Prescription.patient_id == patient_id).order_by(Prescription.id.desc()).all()
    payload = []
    for f in files:
        payload.append(
            {
                "id": f.id,
                "filename": f.filename,
                "uploaded_at": f.uploaded_at,
                "summary": (f.text[:250] + "...") if f.text and len(f.text) > 250 else (f.text or ""),
                "structured": json.loads(f.structured) if f.structured else {},
            }
        )
    return {"success": True, "files": payload}


# ---------------------------
# Dashboard summary endpoint
# ---------------------------
@app.get("/patient/dashboard/{patient_id}")
def get_dashboard(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not patient:
        return {"success": False, "message": "Patient not found"}

    last_checkin = (
        db.query(DailyCheckIn).filter(DailyCheckIn.patient_id == patient_id).order_by(DailyCheckIn.id.desc()).first()
    )

    ai_risk = "Low"
    reason = "Stable condition"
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
            "gender": patient.gender,
            "age": patient.age,
            "cancer_type": patient.cancer_type,
        },
        "ai_risk": {"risk_level": ai_risk, "reason": reason, "message": ai_message},
    }
# ============================================================
# 8️⃣ GET UPLOADED FILES LIST
# ============================================================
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
            "detected_medicines": json.loads(p.structured or "{}").get("medicines", []),
            "preview_url": f"/uploads/{p.filename}"
        })

    return {
        "success": True,
        "count": len(files),
        "files": files
    }



# Health check
@app.get("/")
def root():
    return {"message": "OncoSense + FitLife API running", "version": "3.1"}

from fastapi.staticfiles import StaticFiles
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# Run with: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
