from sqlalchemy import create_engine, Column, Integer, String, Text, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ----------------------
# Database Setup
# ----------------------
DATABASE_URL = "sqlite:///./hospital.db"  # SQLite file (Dev)
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ----------------------
# Tables
# ----------------------

class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, unique=True, index=True)
    name = Column(String)
    gender = Column(String)
    age = Column(Integer)
    cancer_type = Column(String)
    cancer_stage = Column(String)
    speciality = Column(String)

class Doctor(Base):
    __tablename__ = "doctors"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(String, unique=True, index=True)
    password = Column(String)
    name = Column(String, nullable=True)
    speciality = Column(String, nullable=True)
    contact = Column(String, nullable=True)

class CancerPatient(Base):
    __tablename__ = "cancer_patients"
    id = Column(Integer, primary_key=True, index=True)
    hospital_id = Column(String)
    emergency_contact = Column(String)
    uploaded_file_name = Column(String)
    uploaded_file_data = Column(LargeBinary)

class NonCancerPatient(Base):
    __tablename__ = "non_cancer_patients"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(String)
    gender = Column(String)
    contact = Column(String)
    lifestyle = Column(Text)
    uploaded_file_name = Column(String)
    uploaded_file_data = Column(LargeBinary)

class PatientProfile(Base):
    __tablename__ = "patient_profiles"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, unique=True, index=True)

    # Medical History
    previous_surgeries = Column(String)
    other_conditions = Column(String)
    current_medications = Column(String)
    allergies = Column(String)
    family_cancer_history = Column(String)

    # Lifestyle
    smoking = Column(String)
    alcohol = Column(String)
    exercise = Column(String)
    diet = Column(String)
    sleep_quality = Column(String)

    profile_completed = Column(Integer, default=0)

class DailyCheckIn(Base):
    __tablename__ = "daily_checkins"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, index=True)
    date = Column(String)

    # Symptoms
    pain_level = Column(Integer)
    fatigue_level = Column(Integer)
    appetite = Column(String)
    sleep_hours = Column(Integer)
    exercise_done = Column(String)

    # AI-generated
    risk_score = Column(Integer, default=0)
    alert_flag = Column(Integer, default=0)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String)
    risk_level = Column(String)
    reason = Column(Text)
    status = Column(String, default="Pending")

class Prescription(Base):
    __tablename__ = "prescriptions"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, index=True)
    uploaded_at = Column(String)
    filename = Column(String)
    text = Column(Text)
    structured = Column(Text)  # json string

# ----------------------
# Create all tables
# ----------------------
Base.metadata.create_all(bind=engine)

# ----------------------
# Quick session helper
# ----------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------
# Insert default Admin record
# ----------------------
def insert_default_admin():
    db = SessionLocal()
    existing = db.query(Admin).filter(Admin.patient_id == "P001").first()
    if not existing:
        sample = Admin(
            patient_id="P001",
            name="John Doe",
            gender="Male",
            age=45,
            cancer_type="Lung Cancer",
            cancer_stage="Stage 2",
            speciality="Oncology"
        )
        db.add(sample)
        db.commit()
    db.close()

insert_default_admin()
