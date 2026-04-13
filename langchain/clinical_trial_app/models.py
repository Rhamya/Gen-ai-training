"""
Database models for clinical trial system.
Uses SQLAlchemy ORM with PostgreSQL backend.
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, Boolean, Text, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid

Base = declarative_base()


class Trial(Base):
    """Clinical trial protocol and metadata."""
    __tablename__ = "trials"

    id = Column(String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
    trial_number = Column(String(100), unique=True, nullable=False, index=True)
    protocol_title = Column(String(500), nullable=False)
    sponsor = Column(String(200), nullable=False)
    protocol_text = Column(Text, nullable=False)
    
    # Parsed protocol data
    criteria_json = Column(JSON, nullable=False)  # Structured inclusion/exclusion
    inclusion_criteria = Column(JSON, nullable=False)  # Array of criteria
    exclusion_criteria = Column(JSON, nullable=False)  # Array of criteria
    
    # Metadata
    protocol_version = Column(String(20), default="1.0", nullable=False)
    status = Column(String(20), default="active", nullable=False)  # active, archived, draft
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relationships
    screenings = relationship("PatientScreening", back_populates="trial")
    compliance_events = relationship("ComplianceEvent", back_populates="trial")
    audit_logs = relationship("AuditLog", back_populates="trial")
    
    __table_args__ = (
        Index("idx_trial_number_status", "trial_number", "status"),
    )


class PatientScreening(Base):
    """Patient eligibility screening results."""
    __tablename__ = "patient_screenings"

    id = Column(String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
    trial_id = Column(String(50), ForeignKey("trials.id"), nullable=False, index=True)
    patient_id_hash = Column(String(256), nullable=False, index=True)  # SHA256 hash for PII
    
    # Screening results
    eligibility_score = Column(Float, nullable=False)  # 0-100
    recommendation = Column(String(20), nullable=False)  # ELIGIBLE, INELIGIBLE, REVIEW
    confidence_score = Column(Float, nullable=False)  # 0-1
    
    # Criteria evaluation details (JSON for flexibility)
    criteria_evaluation = Column(JSON, nullable=False)
    evidence = Column(JSON, nullable=False)  # Supporting evidence per criterion
    
    # Screening metadata
    screening_status = Column(String(20), default="screened", nullable=False)  # screened, enrolled, withdrawn
    enrollment_date = Column(DateTime(timezone=True), nullable=True)
    withdrawal_reason = Column(String(500), nullable=True)
    
    screened_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    screened_by = Column(String(100), nullable=True)  # User ID (hashed if needed)
    
    # LLM tracking
    llm_model_used = Column(String(100), nullable=False)
    llm_reasoning_trace = Column(Text, nullable=False)  # Full reasoning for audit
    
    # Relationships
    trial = relationship("Trial", back_populates="screenings")
    compliance_events = relationship("ComplianceEvent", back_populates="screening")
    
    __table_args__ = (
        Index("idx_patient_trial", "patient_id_hash", "trial_id"),
        Index("idx_screening_status", "screening_status"),
    )


class PatientRecord(Base):
    """Cached patient clinical data (read-only from EHR)."""
    __tablename__ = "patient_records"

    id = Column(String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_id_hash = Column(String(256), unique=True, nullable=False, index=True)
    
    # Demographics (encrypted in production)
    age = Column(Integer, nullable=True)
    gender = Column(String(10), nullable=True)
    
    # Clinical data (JSON for flexibility)
    diagnoses = Column(JSON, nullable=False, default=list)  # ICD-10 codes
    medications = Column(JSON, nullable=False, default=list)  # RxNorm codes
    allergies = Column(JSON, nullable=False, default=list)
    lab_results = Column(JSON, nullable=False, default=list)  # Most recent labs
    vital_signs = Column(JSON, nullable=False, default=list)
    
    # Sync tracking
    last_ehr_sync = Column(DateTime(timezone=True), nullable=True)
    ehr_sync_status = Column(String(20), default="pending", nullable=False)  # pending, success, error
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    __table_args__ = (
        Index("idx_patient_updated", "patient_id_hash", "updated_at"),
    )


class ComplianceEvent(Base):
    """Protocol deviation and compliance alerts."""
    __tablename__ = "compliance_events"

    id = Column(String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
    trial_id = Column(String(50), ForeignKey("trials.id"), nullable=False, index=True)
    screening_id = Column(String(50), ForeignKey("patient_screenings.id"), nullable=False, index=True)
    patient_id_hash = Column(String(256), nullable=False, index=True)
    
    # Deviation details
    deviation_type = Column(String(100), nullable=False)  # e.g., "lab_threshold_exceeded"
    deviation_description = Column(Text, nullable=False)
    criterion_violated = Column(String(500), nullable=False)
    
    # Severity and action
    severity = Column(String(20), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    alert_status = Column(String(20), default="open", nullable=False)  # open, acknowledged, resolved
    recommended_action = Column(Text, nullable=False)
    
    # Escalation
    escalated_to = Column(String(100), nullable=True)  # User ID
    escalation_ticket_id = Column(String(100), nullable=True)
    
    detected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    trial = relationship("Trial", back_populates="compliance_events")
    screening = relationship("PatientScreening", back_populates="compliance_events")
    
    __table_args__ = (
        Index("idx_compliance_status", "alert_status", "severity"),
        Index("idx_compliance_patient", "patient_id_hash", "detected_at"),
    )


class AuditLog(Base):
    """Immutable audit trail for HIPAA compliance."""
    __tablename__ = "audit_logs"

    id = Column(String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
    audit_id = Column(String(100), unique=True, nullable=False, index=True)  # AUD-YYYYMMDD-XXXXX
    trial_id = Column(String(50), ForeignKey("trials.id"), nullable=True, index=True)
    
    # Actor information
    user_id_hash = Column(String(256), nullable=True)  # Hashed for privacy
    user_role = Column(String(50), nullable=True)  # coordinator, physician, sponsor, admin
    organization = Column(String(200), nullable=True)
    
    # Action details
    action_type = Column(String(100), nullable=False)  # patient_screening, protocol_upload, alert_escalation
    resource_type = Column(String(50), nullable=False)  # trial, patient, compliance_event
    patient_id_hash = Column(String(256), nullable=True, index=True)
    
    # Action specifics
    action_description = Column(Text, nullable=False)
    action_result = Column(String(20), nullable=False)  # success, failure
    
    # System information
    system_agent = Column(String(100), nullable=True)  # Agent name (PatientMatcher, ProtocolParser)
    llm_model = Column(String(100), nullable=True)
    
    # Technical info
    ip_address = Column(String(50), nullable=True)
    request_id = Column(String(100), nullable=True, index=True)
    user_agent = Column(String(500), nullable=True)
    
    # Compliance metadata
    error_message = Column(Text, nullable=True)
    processing_time_ms = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    
    # Relationships
    trial = relationship("Trial", back_populates="audit_logs")
    
    __table_args__ = (
        Index("idx_audit_user_action", "user_id_hash", "action_type", "created_at"),
        Index("idx_audit_resource", "resource_type", "created_at"),
        Index("idx_audit_date", "created_at"),
    )


class User(Base):
    """System users (trial coordinators, physicians, sponsors)."""
    __tablename__ = "users"

    id = Column(String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(200), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Profile
    full_name = Column(String(200), nullable=False)
    role = Column(String(50), nullable=False)  # coordinator, physician, sponsor, admin
    organization = Column(String(200), nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    __table_args__ = (
        Index("idx_user_role", "role"),
    )


class ProtocolVersion(Base):
    """Version control for trial protocols."""
    __tablename__ = "protocol_versions"

    id = Column(String(50), primary_key=True, default=lambda: str(uuid.uuid4()))
    trial_id = Column(String(50), ForeignKey("trials.id"), nullable=False, index=True)
    
    version = Column(String(20), nullable=False)
    protocol_text = Column(Text, nullable=False)
    criteria_json = Column(JSON, nullable=False)
    
    # Change tracking
    change_summary = Column(Text, nullable=True)
    changed_by = Column(String(100), nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    __table_args__ = (
        Index("idx_trial_version", "trial_id", "version"),
    )
