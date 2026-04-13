"""
FastAPI application for clinical trial system.
Main entry point with all API endpoints.
"""

import asyncio
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timezone, timedelta
import jwt
import structlog
import hashlib
from pathlib import Path

from config import get_settings
from database import get_db, init_db
from models import Trial, PatientScreening, User, AuditLog
import models as db_models
from agents import ProtocolParserAgent, PatientMatcherAgent, ComplianceMonitorAgent
from utils import hash_patient_id, generate_audit_id, format_audit_log_entry

# Initialize
app = FastAPI(
    title="Clinical Trial AI System",
    version="1.0.0",
    description="LangChain-based protocol management and patient matching",
)
settings = get_settings()
logger = structlog.get_logger(__name__)

# Initialize agents
protocol_parser = ProtocolParserAgent()
patient_matcher = PatientMatcherAgent()
compliance_monitor = ComplianceMonitorAgent()


# ============ Pydantic Models ============

class TrialCreate(BaseModel):
    """Request model for creating a trial."""
    trial_number: str
    protocol_title: str
    sponsor: str
    protocol_text: str


class PatientScreeningRequest(BaseModel):
    """Request model for screening a patient."""
    trial_id: str
    patient_id: str
    screened_by: Optional[str] = None


class ProtocolUploadResponse(BaseModel):
    """Response model for protocol upload."""
    status: str
    audit_id: str
    trial_id: str
    criteria_count: int
    message: str


class PatientScreeningResponse(BaseModel):
    """Response model for patient screening."""
    status: str
    audit_id: str
    trial_id: str
    patient_id_hash: str
    eligibility_score: float = Field(..., ge=0, le=100)
    recommendation: str
    confidence: float = Field(..., ge=0, le=1)
    criteria_evaluation: List[dict]


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str
    expires_in: int


class UserLogin(BaseModel):
    """User login request."""
    username: str
    password: str


# ============ Authentication & RBAC ============

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """Verify JWT token."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


async def get_current_user(
    token: str = None,
    db: Session = Depends(get_db),
) -> dict:
    """Extract and validate current user from token."""
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token required")
    
    payload = verify_token(token)
    user_id = payload.get("sub")
    
    user = db.query(db_models.User).filter(db_models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    
    return {
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "organization": user.organization,
    }


def require_role(*allowed_roles):
    """RBAC decorator to restrict endpoints by role."""
    async def check_role(current_user: dict = Depends(get_current_user)):
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {current_user['role']} not authorized. Required: {allowed_roles}"
            )
        return current_user
    return check_role


async def audit_log_entry(
    db: Session,
    audit_id: str,
    action_type: str,
    resource_type: str,
    user_id: Optional[str],
    user_role: Optional[str],
    action_result: str,
    patient_id_hash: Optional[str] = None,
    trial_id: Optional[str] = None,
    details: Optional[dict] = None,
) -> None:
    """Create immutable audit log entry."""
    if not settings.enable_audit_logging:
        return
    
    try:
        audit_entry = db_models.AuditLog(
            audit_id=audit_id,
            user_id_hash=hashlib.sha256(user_id.encode()).hexdigest() if user_id else None,
            user_role=user_role,
            action_type=action_type,
            resource_type=resource_type,
            patient_id_hash=patient_id_hash,
            action_result=action_result,
            action_description=str(details) if details else "",
        )
        if trial_id:
            audit_entry.trial_id = trial_id
        
        db.add(audit_entry)
        db.commit()
    except Exception as e:
        logger.error("audit_log_failed", error=str(e))


# ============ Health & Status Endpoints ============

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Clinical Trial AI System",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ============ Authentication Endpoints ============

@app.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """User login endpoint."""
    user = db.query(db_models.User).filter(db_models.User.username == credentials.username).first()
    
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    
    # In production, use bcrypt to verify password
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User account inactive")
    
    access_token = create_access_token(
        data={"sub": user.id, "role": user.role},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )
    
    logger.info("user_login_successful", user_id=user.id, username=user.username)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.access_token_expire_minutes * 60,
    }


# ============ Protocol Management Endpoints ============

@app.post("/trials", response_model=dict)
async def create_trial(
    trial: TrialCreate,
    current_user: dict = Depends(require_role("sponsor", "admin")),
    db: Session = Depends(get_db),
):
    """Create a new clinical trial."""
    audit_id = generate_audit_id()
    
    try:
        trial_obj = db_models.Trial(
            trial_number=trial.trial_number,
            protocol_title=trial.protocol_title,
            sponsor=trial.sponsor,
            protocol_text=trial.protocol_text,
            criteria_json={},
            inclusion_criteria=[],
            exclusion_criteria=[],
        )
        
        db.add(trial_obj)
        db.commit()
        db.refresh(trial_obj)
        
        await audit_log_entry(
            db, audit_id, "trial_created", "trial", 
            current_user["user_id"], current_user["role"], "success",
            trial_id=trial_obj.id
        )
        
        logger.info("trial_created", audit_id=audit_id, trial_id=trial_obj.id)
        
        return {
            "status": "success",
            "trial_id": trial_obj.id,
            "trial_number": trial_obj.trial_number,
            "audit_id": audit_id,
        }
    
    except Exception as e:
        logger.error("trial_creation_failed", audit_id=audit_id, error=str(e))
        await audit_log_entry(
            db, audit_id, "trial_created", "trial",
            current_user["user_id"], current_user["role"], "failure",
            details={"error": str(e)}
        )
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/trials/{trial_id}/parse-protocol")
async def parse_protocol(
    trial_id: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(require_role("sponsor", "coordinator", "admin")),
    db: Session = Depends(get_db),
):
    """Upload and parse a protocol PDF."""
    audit_id = generate_audit_id()
    
    try:
        # Read file content
        content = await file.read()
        # Save temporarily
        temp_path = Path(f"/tmp/{trial_id}_{file.filename}")
        with open(temp_path, "wb") as f:
            f.write(content)
        
        # Parse protocol using agent
        protocol_text = str(content)  # In production, use PDFExtractor
        result = await protocol_parser.parse_protocol(protocol_text, trial_id)
        
        if result["status"] == "success":
            # Update trial in database
            trial = db.query(db_models.Trial).filter(db_models.Trial.id == trial_id).first()
            if trial:
                trial.criteria_json = result["criteria"]
                trial.inclusion_criteria = result["criteria"].get("inclusion_criteria", [])
                trial.exclusion_criteria = result["criteria"].get("exclusion_criteria", [])
                db.commit()
            
            await audit_log_entry(
                db, audit_id, "protocol_parsed", "trial",
                current_user["user_id"], current_user["role"], "success",
                trial_id=trial_id,
                details={"criteria_count": len(result["criteria"].get("inclusion_criteria", []))}
            )
            
            return ProtocolUploadResponse(
                status="success",
                audit_id=audit_id,
                trial_id=trial_id,
                criteria_count=len(result["criteria"].get("inclusion_criteria", [])) + len(result["criteria"].get("exclusion_criteria", [])),
                message="Protocol successfully parsed",
            )
        else:
            raise HTTPException(status_code=400, detail=result.get("error"))
    
    except Exception as e:
        logger.error("protocol_parsing_failed", audit_id=audit_id, trial_id=trial_id, error=str(e))
        await audit_log_entry(
            db, audit_id, "protocol_parsed", "trial",
            current_user["user_id"], current_user["role"], "failure",
            trial_id=trial_id, details={"error": str(e)}
        )
        raise HTTPException(status_code=500, detail=str(e))


# ============ Patient Screening Endpoints ============

@app.post("/screenings", response_model=PatientScreeningResponse)
async def screen_patient(
    request: PatientScreeningRequest,
    current_user: dict = Depends(require_role("coordinator", "physician", "admin")),
    db: Session = Depends(get_db),
):
    """Screen a patient for trial eligibility."""
    audit_id = generate_audit_id()
    patient_id_hash = hash_patient_id(request.patient_id)
    
    try:
        # Get trial criteria
        trial = db.query(db_models.Trial).filter(db_models.Trial.id == request.trial_id).first()
        if not trial:
            raise HTTPException(status_code=404, detail="Trial not found")
        
        # Build criteria list
        all_criteria = trial.inclusion_criteria + trial.exclusion_criteria
        
        # Run screening agent
        result = await patient_matcher.screen_patient(
            request.patient_id,
            request.trial_id,
            all_criteria,
            screened_by=current_user["user_id"],
        )
        
        if result["status"] == "success":
            screening = result["screening"]
            
            # Store screening result in database
            screening_obj = db_models.PatientScreening(
                trial_id=request.trial_id,
                patient_id_hash=patient_id_hash,
                eligibility_score=screening.get("eligibility_score", 0),
                recommendation=screening.get("recommendation", "REVIEW"),
                confidence_score=screening.get("confidence", 0),
                criteria_evaluation=screening.get("criteria_evaluation", []),
                evidence=screening.get("evidence", {}),
                screened_by=current_user["user_id"],
                llm_model_used=settings.default_llm_model,
                llm_reasoning_trace=str(result),
            )
            
            db.add(screening_obj)
            db.commit()
            
            await audit_log_entry(
                db, audit_id, "patient_screened", "patient",
                current_user["user_id"], current_user["role"], "success",
                patient_id_hash=patient_id_hash, trial_id=request.trial_id,
                details={"recommendation": screening.get("recommendation"), "score": screening.get("eligibility_score")}
            )
            
            logger.info(
                "patient_screening_completed",
                audit_id=audit_id,
                trial_id=request.trial_id,
                patient_id_hash=patient_id_hash,
                recommendation=screening.get("recommendation"),
            )
            
            return PatientScreeningResponse(
                status="success",
                audit_id=audit_id,
                trial_id=request.trial_id,
                patient_id_hash=patient_id_hash,
                eligibility_score=screening.get("eligibility_score", 0),
                recommendation=screening.get("recommendation", "REVIEW"),
                confidence=screening.get("confidence", 0),
                criteria_evaluation=screening.get("criteria_evaluation", []),
            )
        else:
            raise HTTPException(status_code=400, detail=result.get("error"))
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error("patient_screening_failed", audit_id=audit_id, trial_id=request.trial_id, error=str(e))
        await audit_log_entry(
            db, audit_id, "patient_screened", "patient",
            current_user["user_id"], current_user["role"], "failure",
            patient_id_hash=patient_id_hash, trial_id=request.trial_id,
            details={"error": str(e)}
        )
        raise HTTPException(status_code=500, detail=str(e))


# ============ Compliance Monitoring Endpoints ============

@app.post("/compliance/check")
async def check_compliance(
    trial_id: str,
    patient_id: str,
    current_user: dict = Depends(require_role("coordinator", "physician", "admin")),
    db: Session = Depends(get_db),
):
    """Check enrolled patient for protocol deviations."""
    audit_id = generate_audit_id()
    patient_id_hash = hash_patient_id(patient_id)
    
    try:
        # Get trial criteria
        trial = db.query(db_models.Trial).filter(db_models.Trial.id == trial_id).first()
        if not trial:
            raise HTTPException(status_code=404, detail="Trial not found")
        
        # Run compliance check
        result = await compliance_monitor.monitor_patient(
            patient_id_hash,
            trial_id,
            trial.inclusion_criteria + trial.exclusion_criteria,
        )
        
        if result["status"] == "success":
            report = result["report"]
            
            await audit_log_entry(
                db, audit_id, "compliance_checked", "patient",
                current_user["user_id"], current_user["role"], "success",
                patient_id_hash=patient_id_hash, trial_id=trial_id,
                details={"deviations": len(report.get("deviations", []))}
            )
            
            return {
                "status": "success",
                "audit_id": audit_id,
                "trial_id": trial_id,
                "patient_id_hash": patient_id_hash,
                "report": report,
            }
        else:
            raise HTTPException(status_code=400, detail=result.get("error"))
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error("compliance_check_failed", audit_id=audit_id, trial_id=trial_id, error=str(e))
        await audit_log_entry(
            db, audit_id, "compliance_checked", "patient",
            current_user["user_id"], current_user["role"], "failure",
            patient_id_hash=patient_id_hash, trial_id=trial_id,
            details={"error": str(e)}
        )
        raise HTTPException(status_code=500, detail=str(e))


# ============ Audit Log Endpoints ============

@app.get("/audit-logs")
async def get_audit_logs(
    trial_id: Optional[str] = None,
    user_role: Optional[str] = None,
    limit: int = 100,
    current_user: dict = Depends(require_role("admin", "sponsor")),
    db: Session = Depends(get_db),
):
    """Retrieve audit logs (admin/sponsor only)."""
    query = db.query(db_models.AuditLog)
    
    if trial_id:
        query = query.filter(db_models.AuditLog.trial_id == trial_id)
    
    if user_role:
        query = query.filter(db_models.AuditLog.user_role == user_role)
    
    logs = query.order_by(db_models.AuditLog.created_at.desc()).limit(limit).all()
    
    return {
        "count": len(logs),
        "logs": [
            {
                "audit_id": log.audit_id,
                "action_type": log.action_type,
                "user_role": log.user_role,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ],
    }


# ============ Startup & Shutdown ============

@app.on_event("startup")
async def startup_event():
    """Initialize database and log startup."""
    logger.info("app_starting", app_name=settings.app_name, env=settings.app_env)
    init_db()


@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown."""
    logger.info("app_shutting_down")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level=settings.log_level.lower(),
    )
