# ============================================================
# main.py — OncoSense Unified Backend (Diet + Smart Medication)
# ============================================================

from fastapi import FastAPI, Form, Depends, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import os, time, json
from database import get_db, init_db, engine, Base
import models
from models import Admin, PatientProfile, Doctor, NutritionPlan, Prescription, Medication
from ai_model import generate_diet_plan, analyze_prescription_file, run_safety_checks, generate_med_schedule
from database import init_db
init_db()  # Ensures DB is always synced at startup

# Initialize DB (create tables)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="OncoSense AI Backend", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


# ============================================================
# Utility Functions
# ============================================================
def now_iso():
    from datetime import datetime
    return datetime.utcnow().isoformat()


def notify_placeholder(recipient: str, title: str, body: str, db: Session = None):
    # Placeholder for future FCM or Twilio notifications
    print(f"[NOTIFY] To:{recipient} | {title} | {body}")


# ============================================================
# 1️⃣ Patient Registration & Onboarding
# ============================================================
@app.post("/patient/register")
async def patient_register(
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    phone: str = Form(...),
    email: str = Form(""),
    cancer_type: str = Form(...),
    cancer_stage: str = Form(...),
    current_treatment: str = Form(""),
    treatment_schedule: str = Form(""),
    allergies: str = Form(""),
    food_allergies: str = Form(""),
    diet_preferences: str = Form(""),
    current_medications: str = Form(""),
    doctor_name: str = Form(""),
    doctor_contact: str = Form(""),
    doctor_email: str = Form(""),
    hospital_name: str = Form(""),
    height_cm: int = Form(None),
    weight_kg: int = Form(None),
    db: Session = Depends(get_db),
):
    patient_id = f"PAT-{int(time.time())}"
    admin = Admin(patient_id=patient_id, name=name, age=age, gender=gender, phone=phone, email=email)
    db.add(admin)
    db.commit()

    # Check or create doctor
    doctor = None
    if doctor_email:
        doctor = db.query(Doctor).filter(Doctor.email == doctor_email).first()
        if not doctor:
            doctor_id = f"DR-{int(time.time())}"
            doctor = Doctor(doctor_id=doctor_id, name=doctor_name, email=doctor_email, phone=doctor_contact)
            db.add(doctor)
            db.commit()

    profile = PatientProfile(
        patient_id=patient_id,
        cancer_type=cancer_type,
        cancer_stage=cancer_stage,
        current_treatment=current_treatment,
        treatment_schedule=treatment_schedule,
        allergies=allergies,
        food_allergies=food_allergies,
        diet_preferences=diet_preferences,
        current_medications=current_medications,
        doctor_id=(doctor.doctor_id if doctor else None),
        doctor_name=(doctor.name if doctor else doctor_name),
        doctor_contact=doctor_contact,
        hospital_name=hospital_name,
        height_cm=height_cm,
        weight_kg=weight_kg,
        profile_completed=True,
        activated=False
    )
    db.add(profile)
    db.commit()

    # Generate AI Diet Plan
    profile_dict = {
        "cancer_type": cancer_type,
        "cancer_stage": cancer_stage,
        "allergies": allergies,
        "food_allergies": food_allergies,
        "diet_preferences": diet_preferences,
        "current_treatment": current_treatment,
        "height_cm": height_cm,
        "weight_kg": weight_kg
    }
    diet_plan = generate_diet_plan(profile_dict)
    plan_record = NutritionPlan(
        patient_id=patient_id,
        plan_json=json.dumps(diet_plan),
        status="pending"
    )
    db.add(plan_record)
    db.commit()

    # Notify doctor
    if doctor:
        notify_placeholder(doctor.doctor_id, "New Patient Registered", f"Diet plan for {name} pending your review.", db)

    return {
        "success": True,
        "patient_id": patient_id,
        "message": "Patient registered successfully. AI diet plan sent to doctor for approval."
    }


# ============================================================
# 2️⃣ Doctor Approves Diet Plan
# ============================================================
@app.post("/doctor/approve_diet/{plan_id}")
async def doctor_approve_diet(plan_id: int, doctor_id: str = Form(...), approve: bool = Form(True), db: Session = Depends(get_db)):
    plan = db.query(NutritionPlan).filter(NutritionPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Plan not found")
    plan.status = "approved" if approve else "rejected"
    plan.approved_by = doctor_id
    plan.approved_at = now_iso()
    db.commit()
    notify_placeholder(plan.patient_id, "Diet Plan Status", f"Your diet plan was {'approved' if approve else 'rejected'} by doctor.", db)
    return {"success": True, "status": plan.status}


# ============================================================
# 3️⃣ Get Active Diet Plan
# ============================================================
@app.get("/patient/diet_plan/{patient_id}")
async def get_diet_plan(patient_id: str, db: Session = Depends(get_db)):
    plan = db.query(NutritionPlan).filter(
        NutritionPlan.patient_id == patient_id,
        NutritionPlan.status == "approved"
    ).order_by(NutritionPlan.created_at.desc()).first()
    if not plan:
        return {"success": False, "message": "No approved diet plan yet."}
    return {"success": True, "plan": json.loads(plan.plan_json), "approved_by": plan.approved_by}


# ============================================================
# 4️⃣ Upload Prescription + AI Safety Analysis
# ============================================================
@app.post("/patient/upload_prescription/{patient_id}")
async def upload_prescription(patient_id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    profile = db.query(PatientProfile).filter(PatientProfile.patient_id == patient_id).first()
    if not profile:
        raise HTTPException(404, "Patient not found")

    filename = f"{patient_id}_{int(time.time())}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(await file.read())

    # Run AI OCR + safety checks
    ai_result = analyze_prescription_file(filepath)
    safety_report = run_safety_checks(ai_result, profile)

    pres = Prescription(
        patient_id=patient_id,
        filename=filename,
        text=(ai_result.get("raw_text") or "")[:4000],
        structured=json.dumps(ai_result.get("medicines", [])),
        status="pending"
    )

    db.add(pres)
    db.commit()

    # Notify doctor for review
    if profile.doctor_id:
        notify_placeholder(profile.doctor_id, "Prescription Uploaded", f"Patient {patient_id} uploaded a new prescription.", db)

    return {
        "success": True,
        "message": "Prescription analyzed and sent for doctor review.",
        "ai_result": ai_result,
        "safety_report": safety_report,
        "preview_url": f"/uploads/{filename}"
    }


# ============================================================
# 5️⃣ Doctor Reviews & Approves Prescription
# ============================================================
@app.post("/doctor/review_prescription/{prescription_id}")
async def doctor_review_prescription(prescription_id: int, doctor_id: str = Form(...), approve: bool = Form(True), db: Session = Depends(get_db)):
    pres = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not pres:
        raise HTTPException(404, "Prescription not found")

    meds = json.loads(pres.structured or "[]")
    if approve:
        added = []
        for m in meds:
            plan = generate_med_schedule(m.get("name"), m.get("dosage", ""), m.get("frequency", "As prescribed"))
            med = Medication(
                patient_id=pres.patient_id,
                name=m.get("name"),
                dosage=m.get("dosage"),
                frequency=m.get("frequency"),
                purpose=m.get("purpose", ""),
                doctor_approved=True,
                active=True,
                schedule=json.dumps(plan)
            )
            db.add(med)
            db.commit()
            added.append({"id": med.id, "name": med.name})
        pres.status = "approved"
        db.commit()
        notify_placeholder(pres.patient_id, "Prescription Approved", f"{len(added)} medicines added to your schedule.", db)
        return {"success": True, "added": added}
    else:
        pres.status = "rejected"
        db.commit()
        notify_placeholder(pres.patient_id, "Prescription Rejected", "Doctor rejected the prescription.", db)
        return {"success": True, "message": "Prescription rejected"}


# ============================================================
# 6️⃣ Patient View Active Medications
# ============================================================
@app.get("/patient/medications/{patient_id}")
async def list_medications(patient_id: str, db: Session = Depends(get_db)):
    meds = db.query(Medication).filter(Medication.patient_id == patient_id, Medication.active == True).all()
    result = []
    for m in meds:
        schedule = json.loads(m.schedule) if m.schedule else {}
        result.append({
            "id": m.id,
            "name": m.name,
            "dosage": m.dosage,
            "frequency": m.frequency,
            "purpose": m.purpose,
            "doctor_approved": m.doctor_approved,
            "schedule": schedule
        })
    return {"success": True, "count": len(result), "medications": result}


# ============================================================
# 7️⃣ Simple Login
# ============================================================
@app.post("/patient/login")
async def patient_login(patient_id: str = Form(...), db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    if not admin:
        return {"success": False, "message": "Patient not found"}
    profile = db.query(PatientProfile).filter(PatientProfile.patient_id == patient_id).first()
    return {
        "success": True,
        "patient_id": admin.patient_id,
        "name": admin.name,
        "profile": {
            "cancer_type": profile.cancer_type if profile else None,
            "cancer_stage": profile.cancer_stage if profile else None,
            "activated": profile.activated if profile else False
        }
    }


# ============================================================
# 8️⃣ Health Check
# ============================================================
@app.get("/")
def root():
    return {"message": "✅ OncoSense AI backend running (Diet + Smart Medication)"}
