from sqlalchemy import create_engine, Column, Integer, String, Text, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./hospital.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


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


class PatientProfile(Base):
    __tablename__ = "patient_profiles"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, unique=True, index=True)
    previous_surgeries = Column(String)
    other_conditions = Column(String)
    current_medications = Column(String)
    allergies = Column(String)
    family_cancer_history = Column(String)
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
    pain_level = Column(Integer)
    fatigue_level = Column(Integer)
    appetite = Column(String)
    sleep_hours = Column(Integer)
    exercise_done = Column(String)
    headache_level = Column(Integer, default=0)
    vision_issue = Column(String, default="no")
    dizziness = Column(String, default="no")
    risk_score = Column(Integer, default=0)
    alert_flag = Column(Integer, default=0)

    # 🧠 Added for AI 7-day high-risk tracking
    consecutive_high_days = Column(Integer, default=0)


class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, index=True)
    risk_level = Column(String)
    reason = Column(String)
    status = Column(String)
    created_at = Column(String, default=lambda: datetime.utcnow().isoformat())


class Prescription(Base):
    __tablename__ = "prescriptions"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, index=True)
    uploaded_at = Column(String)
    filename = Column(String)
    text = Column(Text)
    structured = Column(Text)
class GeneralPatient(Base):
    __tablename__ = "general_patients"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    contact = Column(String)
    lifestyle = Column(String)


# NEW — Daily Health Check-ins for Non-Cancer
class GeneralCheckIn(Base):
    __tablename__ = "general_checkins"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer)
    date = Column(String)
    mood = Column(Integer)
    stress = Column(Integer)
    sleep_hours = Column(Integer)
    activity_level = Column(String)
    diet_quality = Column(String)
    risk_score = Column(Integer, default=0)
    alert_flag = Column(Integer, default=0)



Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def insert_default_data():
    """Insert sample patients for testing"""
    db = SessionLocal()
    patients = [
        Admin(patient_id="P001", name="John Doe", gender="Male", age=45,
              cancer_type="Lung Cancer", cancer_stage="Stage 2", speciality="Oncology"),
        Admin(patient_id="P002", name="Mary Smith", gender="Female", age=52,
              cancer_type="Breast Cancer", cancer_stage="Stage 1", speciality="Oncology"),
        Admin(patient_id="P003", name="David Lee", gender="Male", age=38,
              cancer_type="Brain Tumor", cancer_stage="Stage 3", speciality="Neurosurgery"),
    ]

    for patient in patients:
        existing = db.query(Admin).filter(Admin.patient_id == patient.patient_id).first()
        if not existing:
            db.add(patient)

    db.commit()
    db.close()


insert_default_data()
