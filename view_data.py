from database import SessionLocal, Admin

db = SessionLocal()

patients = db.query(Admin).all()
for p in patients:
    print(p.patient_id, p.name, p.gender, p.age, p.cancer_type, p.cancer_stage, p.speciality)

db.close()
