# ============================================================
# models.py
# ============================================================
from sqlalchemy import Column, String, Integer, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, unique=True)
    name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    phone = Column(String)
    email = Column(String)


class Doctor(Base):
    __tablename__ = "doctors"
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(String, unique=True)
    name = Column(String)
    email = Column(String)
    phone = Column(String)


class PatientProfile(Base):
    __tablename__ = "patient_profiles"
    id = Column(Integer, primary_key=True)
    patient_id = Column(String)
    cancer_type = Column(String)
    cancer_stage = Column(String)
    current_treatment = Column(String)
    treatment_schedule = Column(String)
    allergies = Column(Text)
    food_allergies = Column(Text)
    diet_preferences = Column(Text)
    current_medications = Column(Text)
    doctor_id = Column(String)
    doctor_name = Column(String)
    doctor_contact = Column(String)
    hospital_name = Column(String)
    height_cm = Column(Integer)
    weight_kg = Column(Integer)
    profile_completed = Column(Boolean, default=False)
    activated = Column(Boolean, default=False)


class NutritionPlan(Base):
    __tablename__ = "nutrition_plans"
    id = Column(Integer, primary_key=True)
    patient_id = Column(String)
    plan_json = Column(Text)
    status = Column(String, default="pending")
    approved_by = Column(String)
    approved_at = Column(String)
    created_at = Column(String)


class Prescription(Base):
    __tablename__ = "prescriptions"
    id = Column(Integer, primary_key=True)
    patient_id = Column(String)
    filename = Column(String)
    text = Column(Text)
    structured = Column(Text)
    ai_feedback = Column(Text)   # ✅ <-- ADD THIS LINE
    status = Column(String, default="pending")
    doctor_notified = Column(Boolean, default=False)
    uploaded_at = Column(String)


class Medication(Base):
    __tablename__ = "medications"
    id = Column(Integer, primary_key=True)
    patient_id = Column(String)
    name = Column(String)
    dosage = Column(String)
    frequency = Column(String)
    purpose = Column(String)
    doctor_approved = Column(Boolean, default=False)
    active = Column(Boolean, default=True)
    schedule = Column(Text)  # ✅ Ensure this is included
    added_on = Column(String)
