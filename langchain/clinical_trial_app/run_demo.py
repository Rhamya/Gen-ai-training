#!/usr/bin/env python
"""
Quick startup script for clinical trial app demo.
Initializes in-memory database and starts FastAPI server.
"""

import os
import sys
import asyncio
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

def setup_demo_db():
    """Initialize demo database."""
    print("\n" + "="*60)
    print("Clinical Trial AI System - Demo Startup")
    print("="*60 + "\n")
    
    from database import init_db
    from models import User, Trial
    from sqlalchemy.orm import Session
    from database import SessionLocal
    import hashlib
    
    print("✓ Initializing in-memory database...")
    init_db()
    
    # Create demo users
    db = SessionLocal()
    
    demo_users = [
        ("coordinator@site1.com", "Coordinator", "coordinator"),
        ("physician@hospital.com", "Physician", "physician"),
        ("sponsor@pharma.com", "Sponsor", "sponsor"),
        ("admin@system.com", "Admin", "admin"),
    ]
    
    for email, name, role in demo_users:
        existing = db.query(User).filter(User.username == email).first()
        if not existing:
            user = User(
                username=email,
                email=email,
                full_name=name,
                role=role,
                organization="Demo Org",
                hashed_password=hashlib.sha256("password123".encode()).hexdigest(),
                is_active=True,
                is_verified=True,
            )
            db.add(user)
    
    # Create demo trial
    existing_trial = db.query(Trial).filter(Trial.trial_number == "TRIAL-DEMO-2026").first()
    if not existing_trial:
        trial = Trial(
            trial_number="TRIAL-DEMO-2026",
            protocol_title="Demo: Type 2 Diabetes Study",
            sponsor="Demo Pharma Inc.",
            protocol_text="This is a demonstration trial protocol for testing.",
            criteria_json={
                "inclusion": [
                    {"criterion": "Age 18-75", "type": "demographic"},
                    {"criterion": "Type 2 Diabetes", "type": "diagnosis"}
                ],
                "exclusion": [
                    {"criterion": "Severe kidney disease", "type": "lab"}
                ]
            },
            inclusion_criteria=[
                {"criterion": "Age 18-75", "type": "demographic"},
                {"criterion": "Type 2 Diabetes", "type": "diagnosis"}
            ],
            exclusion_criteria=[
                {"criterion": "Severe kidney disease", "type": "lab"}
            ],
            status="active",
        )
        db.add(trial)
    
    db.commit()
    db.close()
    
    print("✓ Demo database initialized\n")
    print("Demo Accounts:")
    print("  👤 Coordinator: coordinator@site1.com / password123")
    print("  👨‍⚕️  Physician:   physician@hospital.com / password123")
    print("  🏢 Sponsor:     sponsor@pharma.com / password123")
    print("  ⚙️  Admin:       admin@system.com / password123\n")
    print("Demo Trial:")
    print("  🔬 TRIAL-DEMO-2026: Type 2 Diabetes Study\n")


def start_server():
    """Start FastAPI development server."""
    import uvicorn
    
    print("="*60)
    print("Starting FastAPI Server...")
    print("="*60)
    print("\n📍 API available at: http://localhost:8000")
    print("📚 API documentation: http://localhost:8000/docs")
    print("📖 ReDoc documentation: http://localhost:8000/redoc")
    print("\n⚠️  Using in-memory SQLite database (not persisted)")
    print("💾 Data will be lost on restart\n")
    print("="*60 + "\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    try:
        setup_demo_db()
        start_server()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
