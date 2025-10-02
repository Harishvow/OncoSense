from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import List

app = FastAPI()

# ----------------------
# CORS
# ----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------
# Paths
# ----------------------
BASE_DIR = Path(__file__).parent
HTML_DIR = BASE_DIR / "templates"  # Put your 4 HTML files here
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# ----------------------
# Mock Users
# ----------------------
admins = {"admin123": "password123"}
doctors = {"doc001": "docpass"}

# ===========================
# Serve HTML pages
# ===========================
@app.get("/", response_class=FileResponse)
async def hospital_dashboard():
    return FileResponse(HTML_DIR / "hospital_dashboard.html")

@app.get("/index", response_class=FileResponse)
async def index_page():
    return FileResponse(HTML_DIR / "index.html")

@app.get("/cancer-patient-input", response_class=FileResponse)
async def cancer_input_page():
    return FileResponse(HTML_DIR / "cancer-patient-input.html")

@app.get("/non-cancer-patient-input", response_class=FileResponse)
async def non_cancer_input_page():
    return FileResponse(HTML_DIR / "non-cancer-patient-input.html")

# ===========================
# Admin Login
# ===========================
@app.post("/admin/login")
async def admin_login(admin_id: str = Form(...), password: str = Form(...)):
    if admins.get(admin_id) == password:
        return JSONResponse({"success": True, "role": "admin"})
    return JSONResponse({"success": False, "message": "Invalid Admin Credentials"})

# ===========================
# Doctor Login
# ===========================
@app.post("/doctor/login")
async def doctor_login(doctor_id: str = Form(...), password: str = Form(...)):
    if doctors.get(doctor_id) == password:
        return JSONResponse({"success": True, "role": "doctor"})
    return JSONResponse({"success": False, "message": "Invalid Doctor Credentials"})

# ===========================
# Cancer Patient Submission
# ===========================
@app.post("/cancer-patient-input/")
async def submit_cancer_patient(
    hospital_id: str = Form(...),
    emergency_contact: str = Form(...),
    medical_records: UploadFile = File(...)
):
    # Save uploaded file
    file_path = UPLOAD_DIR / medical_records.filename
    with open(file_path, "wb") as f:
        f.write(await medical_records.read())

    return JSONResponse({
        "hospital_id": hospital_id,
        "emergency_contact": emergency_contact,
        "uploaded_file": medical_records.filename
    })

# ===========================
# Non-Cancer Patient Submission
# ===========================
@app.post("/non-cancer-patient-input/")
async def submit_non_cancer_patient(
    name: str = Form(...),
    age: str = Form(...),
    gender: str = Form(...),
    contact: str = Form(...),
    lifestyle: List[str] = Form([]),
    health_records: UploadFile = File(...)
):
    # Save uploaded file
    file_path = UPLOAD_DIR / health_records.filename
    with open(file_path, "wb") as f:
        f.write(await health_records.read())

    return JSONResponse({
        "name": name,
        "age": age,
        "gender": gender,
        "contact": contact,
        "lifestyle": ", ".join(lifestyle),
        "uploaded_file": health_records.filename
    })

# ===========================
# Optional: Admin & Doctor Routes
# ===========================
@app.get("/admin/doctors")
async def manage_doctors():
    return {"doctors": ["Dr. John", "Dr. Smith", "Dr. Alice"]}

@app.get("/admin/patients")
async def view_patients():
    return {"patients": ["Patient A", "Patient B", "Patient C"]}

@app.get("/admin/reports")
async def analytics_reports():
    return {"reports": "Analytics data here"}

@app.get("/admin/settings")
async def system_settings():
    return {"settings": "System settings here"}

@app.get("/doctor/new-patient")
async def new_patient():
    return {"message": "Form for entering new patient data"}

@app.get("/doctor/history")
async def patient_history():
    return {"history": "Patient history records"}

@app.post("/doctor/predict")
async def cancer_prediction(patient_id: str = Form(...)):
    return {"patient_id": patient_id, "prediction": "Low Risk"}

@app.get("/doctor/non-cancer")
async def non_cancer_cases():
    return {"cases": ["Case X", "Case Y", "Case Z"]}
