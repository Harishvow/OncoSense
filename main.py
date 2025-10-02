from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI()

# Enable CORS for frontend testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or set your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads directory exists
os.makedirs("uploads", exist_ok=True)

# ---------- Serve HTML pages ----------
@app.get("/", response_class=HTMLResponse)
async def home():
    return FileResponse("templates/index.html")

@app.get("/cancer-form", response_class=HTMLResponse)
async def cancer_form():
    return FileResponse("templates/cancer_patient.html")

@app.get("/non-cancer-form", response_class=HTMLResponse)
async def non_cancer_form():
    return FileResponse("templates/non_cancer_patient.html")

# ---------- API Routes ----------
@app.post("/cancer-patient-input/")
async def cancer_patient_input(
    hospital_id: str = Form(...),
    emergency_contact: str = Form(...),
    medical_records: UploadFile = File(...)
):
    # Save uploaded file
    file_location = f"uploads/{medical_records.filename}"
    with open(file_location, "wb") as f:
        f.write(await medical_records.read())

    return JSONResponse({
        "hospital_id": hospital_id,
        "emergency_contact": emergency_contact,
        "uploaded_file": medical_records.filename
    })


@app.post("/non-cancer-patient-input/")
async def non_cancer_patient_input(
    name: str = Form(...),
    age: str = Form(...),
    gender: str = Form(...),
    contact: str = Form(...),
    lifestyle: list[str] = Form([]),  # multiple checkboxes
    health_records: UploadFile = File(...)
):
    # Save uploaded file
    file_location = f"uploads/{health_records.filename}"
    with open(file_location, "wb") as f:
        f.write(await health_records.read())

    return JSONResponse({
        "name": name,
        "age": age,
        "gender": gender,
        "contact": contact,
        "lifestyle": lifestyle,
        "uploaded_file": health_records.filename
    })

