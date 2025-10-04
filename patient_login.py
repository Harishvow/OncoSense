from database import SessionLocal, Admin

def patient_login(patient_id: str):
    db = SessionLocal()
    patient = db.query(Admin).filter(Admin.patient_id == patient_id).first()
    db.close()

    if patient:
        print("✅ Login Successful!")
        print(f"Welcome {patient.name} ({patient.gender}, {patient.age} years old)")
        print(f"Cancer Type: {patient.cancer_type}")
        print(f"Stage: {patient.cancer_stage}")
        print(f"Speciality: {patient.speciality}")
    else:
        print("❌ Login Failed! Patient ID not found.")


# -----------------------------
# Example usage
# -----------------------------
if __name__ == "__main__":
    patient_login("P001")   # Should succeed if inserted earlier
    patient_login("P999")   # Should fail
