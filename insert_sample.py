from database import SessionLocal, Admin

db = SessionLocal()

# Sample patient record
new_patient = Admin(
    patient_id="P001",
    name="John Doe",
    gender="Male",
    age=45,
    cancer_type="Lung Cancer",
    cancer_stage="Stage II",
    speciality="Pulmonology"
)

db.add(new_patient)
db.commit()
db.refresh(new_patient)

print("✅ Inserted:", new_patient.patient_id, new_patient.name)

db.close()
