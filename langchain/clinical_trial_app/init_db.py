"""
Initialization script for setting up database with sample data.
Run this after starting the app to create test trials and users.

Usage:
    python init_db.py
"""

from database import SessionLocal, engine
from models import Base, User, Trial
import hashlib
from datetime import datetime, timezone


def init_database():
    """Create all database tables."""
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created")


def create_sample_users():
    """Create sample users for testing."""
    db = SessionLocal()
    
    # Sample users with different roles
    users_data = [
        {
            "username": "coordinator@site1.com",
            "email": "coordinator@site1.com",
            "full_name": "Jane Smith",
            "role": "coordinator",
            "organization": "Research Site 1",
            "hashed_password": hashlib.sha256("password123".encode()).hexdigest(),
        },
        {
            "username": "physician@hospital.com",
            "email": "physician@hospital.com",
            "full_name": "Dr. John Doe",
            "role": "physician",
            "organization": "City Hospital",
            "hashed_password": hashlib.sha256("password123".encode()).hexdigest(),
        },
        {
            "username": "sponsor@pharma.com",
            "email": "sponsor@pharma.com",
            "full_name": "Alice Johnson",
            "role": "sponsor",
            "organization": "PharmaCorp Inc.",
            "hashed_password": hashlib.sha256("password123".encode()).hexdigest(),
        },
        {
            "username": "admin@system.com",
            "email": "admin@system.com",
            "full_name": "System Admin",
            "role": "admin",
            "organization": "Clinical Trial System",
            "hashed_password": hashlib.sha256("password123".encode()).hexdigest(),
        },
    ]
    
    for user_data in users_data:
        # Check if user already exists
        existing = db.query(User).filter(User.username == user_data["username"]).first()
        if not existing:
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                full_name=user_data["full_name"],
                role=user_data["role"],
                organization=user_data["organization"],
                hashed_password=user_data["hashed_password"],
                is_active=True,
                is_verified=True,
            )
            db.add(user)
            print(f"✓ Created user: {user_data['username']} ({user_data['role']})")
    
    db.commit()
    db.close()


def create_sample_trial():
    """Create a sample trial for testing."""
    db = SessionLocal()
    
    sample_protocol = """
    CLINICAL TRIAL PROTOCOL
    Title: Phase 3 Type 2 Diabetes Management Study
    Version: 1.0
    
    INCLUSION CRITERIA:
    1. Age 18-75 years old
    2. Diagnosed Type 2 Diabetes Mellitus (ICD-10: E11)
    3. HbA1c between 6.5% and 10% at screening
    4. Stable renal function (eGFR ≥ 30 mL/min/1.73m²)
    5. Willingness to participate in all study visits
    
    EXCLUSION CRITERIA:
    1. Type 1 Diabetes or secondary diabetes
    2. Severe renal impairment (eGFR < 30 mL/min)
    3. Acute illness or hospitalization in past 30 days
    4. Pregnant or nursing females
    5. Use of other investigational drugs within 30 days
    """
    
    # Check if trial already exists
    existing = db.query(Trial).filter(Trial.trial_number == "TRIAL-2026-001").first()
    if not existing:
        trial = Trial(
            trial_number="TRIAL-2026-001",
            protocol_title="Phase 3 Type 2 Diabetes Management Study",
            sponsor="Clinical Research Inc.",
            protocol_text=sample_protocol,
            criteria_json={
                "inclusion_criteria": [
                    {
                        "criterion": "Age 18-75",
                        "type": "demographic",
                        "details": {"min": 18, "max": 75}
                    },
                    {
                        "criterion": "Type 2 Diabetes Mellitus",
                        "type": "diagnosis_based",
                        "details": {"icd_code": "E11"}
                    },
                    {
                        "criterion": "HbA1c 6.5-10%",
                        "type": "lab_based",
                        "details": {"test": "HbA1c", "min": 6.5, "max": 10.0, "unit": "%"}
                    },
                    {
                        "criterion": "eGFR ≥ 30",
                        "type": "lab_based",
                        "details": {"test": "eGFR", "min": 30, "operator": ">=", "unit": "mL/min"}
                    },
                ],
                "exclusion_criteria": [
                    {
                        "criterion": "Type 1 Diabetes",
                        "type": "diagnosis_based",
                        "details": {"icd_code": "E10"}
                    },
                    {
                        "criterion": "Severe renal impairment",
                        "type": "lab_based",
                        "details": {"test": "eGFR", "max": 30, "operator": "<", "unit": "mL/min"}
                    },
                    {
                        "criterion": "Acute illness in past 30 days",
                        "type": "medical_history",
                        "details": {"days_back": 30}
                    },
                ]
            },
            inclusion_criteria=[
                {
                    "criterion": "Age 18-75",
                    "type": "demographic",
                    "details": {"min": 18, "max": 75}
                },
                {
                    "criterion": "Type 2 Diabetes Mellitus",
                    "type": "diagnosis_based",
                    "details": {"icd_code": "E11"}
                },
                {
                    "criterion": "HbA1c 6.5-10%",
                    "type": "lab_based",
                    "details": {"test": "HbA1c", "min": 6.5, "max": 10.0, "unit": "%"}
                },
                {
                    "criterion": "eGFR ≥ 30",
                    "type": "lab_based",
                    "details": {"test": "eGFR", "min": 30, "operator": ">=", "unit": "mL/min"}
                },
            ],
            exclusion_criteria=[
                {
                    "criterion": "Type 1 Diabetes",
                    "type": "diagnosis_based",
                    "details": {"icd_code": "E10"}
                },
                {
                    "criterion": "Severe renal impairment",
                    "type": "lab_based",
                    "details": {"test": "eGFR", "max": 30, "operator": "<", "unit": "mL/min"}
                },
                {
                    "criterion": "Acute illness in past 30 days",
                    "type": "medical_history",
                    "details": {"days_back": 30}
                },
            ],
            status="active",
            protocol_version="1.0",
        )
        db.add(trial)
        db.commit()
        print(f"✓ Created trial: {trial.trial_number}")
    else:
        print(f"✓ Trial {existing.trial_number} already exists")
    
    db.close()


def main():
    """Run all initialization steps."""
    print("\n" + "="*50)
    print("Clinical Trial AI System - Database Initialization")
    print("="*50 + "\n")
    
    try:
        init_database()
        create_sample_users()
        create_sample_trial()
        
        print("\n" + "="*50)
        print("✓ Initialization Complete!")
        print("="*50)
        print("\nTest Credentials:")
        print("  Coordinator: coordinator@site1.com / password123")
        print("  Physician:   physician@hospital.com / password123")
        print("  Sponsor:     sponsor@pharma.com / password123")
        print("  Admin:       admin@system.com / password123")
        print("\nTest Trial:")
        print("  Trial ID: TRIAL-2026-001")
        print("  Protocol: Phase 3 Type 2 Diabetes Management Study")
        print("\n")
        
    except Exception as e:
        print(f"✗ Initialization failed: {str(e)}")
        raise


if __name__ == "__main__":
    main()
