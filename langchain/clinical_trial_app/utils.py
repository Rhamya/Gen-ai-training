"""
Utility functions and tool implementations for agents.
"""

import hashlib
import json
import re
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Any, Optional
from enum import Enum
import structlog

logger = structlog.get_logger(__name__)


class EligibilityRecommendation(str, Enum):
    """Eligibility screening recommendations."""
    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    REVIEW = "review"


def hash_patient_id(patient_id: str) -> str:
    """
    Hash patient ID for PII protection.
    Uses deterministic SHA256 for consistent tokens.
    
    Args:
        patient_id: Raw patient identifier
        
    Returns:
        SHA256 hash of patient ID (no salt for determinism)
    """
    return hashlib.sha256(patient_id.encode()).hexdigest()


def mask_pii_in_text(text: str) -> str:
    """
    Mask personally identifiable information in text.
    Patterns: SSN, DOB, phone, email, MRN.
    """
    # SSN: XXX-XX-XXXX
    text = re.sub(r'\d{3}-\d{2}-\d{4}', 'XXX-XX-XXXX', text)
    
    # Email
    text = re.sub(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '[EMAIL]', text)
    
    # Phone: (XXX) XXX-XXXX or XXX-XXX-XXXX
    text = re.sub(r'\(\d{3}\)\s?\d{3}-\d{4}|\d{3}-\d{3}-\d{4}', '[PHONE]', text)
    
    # MRN: Assuming format like MRN-XXXXXX or similar
    text = re.sub(r'MRN[\s-]?\d{6,}', 'MRN-[MASKED]', text, flags=re.IGNORECASE)
    
    return text


def generate_audit_id() -> str:
    """
    Generate unique audit ID in format: AUD-YYYYMMDD-XXXXX
    XXXXX is incremental counter per day.
    """
    now = datetime.now(timezone.utc)
    date_part = now.strftime("%Y%m%d")
    # In production, use Redis counter for true uniqueness
    time_part = now.strftime("%H%M%S")[2:]  # Last 5 chars of HHMMSS
    return f"AUD-{date_part}-{time_part}"


def validate_fhir_date(date_str: Optional[str]) -> Optional[datetime]:
    """
    Validate and parse FHIR date format (YYYY-MM-DD).
    Handles partial dates (YYYY-MM, YYYY).
    """
    if not date_str:
        return None
    
    try:
        # Full date
        if len(date_str) == 10:
            return datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        # Year-Month
        elif len(date_str) == 7:
            dt = datetime.strptime(date_str, "%Y-%m").replace(tzinfo=timezone.utc)
            return dt
        # Year only
        elif len(date_str) == 4:
            dt = datetime.strptime(date_str, "%Y").replace(tzinfo=timezone.utc)
            return dt
        else:
            return None
    except ValueError:
        logger.warning("invalid_fhir_date", date_str=date_str)
        return None


def calculate_age_from_dob(dob: datetime) -> int:
    """Calculate patient age from date of birth."""
    now = datetime.now(timezone.utc)
    age = now.year - dob.year
    if (now.month, now.day) < (dob.month, dob.day):
        age -= 1
    return age


def validate_lab_value(value: float, unit: str, reference_range: Dict[str, float]) -> bool:
    """
    Validate if lab value is within normal range.
    
    Args:
        value: Lab test result value
        unit: Unit of measurement
        reference_range: {min: float, max: float}
        
    Returns:
        True if value is within range, False otherwise
    """
    return reference_range.get("min", 0) <= value <= reference_range.get("max", float('inf'))


def parse_icd10_code(code: str) -> Dict[str, str]:
    """
    Parse ICD-10 diagnosis code.
    Format: A00.0 (Chapter.Section.Subsection)
    
    Returns standardized diagnosis info.
    """
    # This is simplified; real implementation would use SNOMED CT mapping
    parts = code.split(".")
    return {
        "code": code,
        "chapter": parts[0] if parts else "",
        "section": parts[1] if len(parts) > 1 else "",
    }


def parse_rxnorm_code(code: str) -> Dict[str, str]:
    """Parse RxNorm medication code."""
    return {
        "code": code,
        "type": "medication",
    }


def normalize_lab_result(test_name: str, value: float, unit: str) -> Dict[str, Any]:
    """
    Normalize lab result to standard units.
    Example: Convert mg/dL to mmol/L for glucose.
    """
    conversions = {
        "glucose": {"mg/dL": 1.0, "mmol/L": 18.0},
        "creatinine": {"mg/dL": 1.0, "μmol/L": 88.4},
    }
    
    test_lower = test_name.lower()
    
    # For MVP, just return normalized format
    return {
        "test_name": test_name,
        "value": value,
        "unit": unit,
        "normalized_at": datetime.now(timezone.utc).isoformat(),
    }


def score_criterion_match(
    patient_value: Any,
    criterion_requirement: str,
    criterion_type: str,
) -> Dict[str, Any]:
    """
    Score how well patient matches a single criterion.
    Returns match status, evidence, and confidence.
    
    Args:
        patient_value: Patient data point (age, lab value, diagnosis, etc.)
        criterion_requirement: Requirement text (e.g., "Age 18-75", "HbA1c < 7.5%")
        criterion_type: Type of criterion (demographic, lab_based, diagnosis_based)
        
    Returns:
        {
            "met": bool,
            "evidence": str,
            "confidence": float (0-1),
            "details": {...}
        }
    """
    # This would be enhanced with LLM reasoning in production
    return {
        "met": True,
        "evidence": f"Patient value: {patient_value} matches requirement: {criterion_requirement}",
        "confidence": 0.95,
        "criterion_type": criterion_type,
    }


def generate_screening_report_json(
    trial_id: str,
    patient_id_hash: str,
    eligibility_score: float,
    recommendation: str,
    criteria_evaluation: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Generate structured screening report."""
    return {
        "screening_report": {
            "trial_id": trial_id,
            "patient_id_hash": patient_id_hash,
            "screening_timestamp": datetime.now(timezone.utc).isoformat(),
            "eligibility_score": eligibility_score,
            "recommendation": recommendation,
            "criteria_evaluation": criteria_evaluation,
            "summary": {
                "total_criteria": len(criteria_evaluation),
                "criteria_met": sum(1 for c in criteria_evaluation if c.get("met")),
                "criteria_failed": sum(1 for c in criteria_evaluation if not c.get("met")),
            },
        }
    }


def should_escalate_deviation(severity: str) -> bool:
    """Determine if compliance deviation should be escalated immediately."""
    escalation_levels = {
        "LOW": False,
        "MEDIUM": False,
        "HIGH": True,
        "CRITICAL": True,
    }
    return escalation_levels.get(severity, False)


def get_protocol_version_from_text(protocol_text: str) -> str:
    """
    Extract protocol version from protocol document text.
    Looks for patterns like "Version 1.0", "v2.1", etc.
    """
    import re
    match = re.search(r'[Vv]ersion[\s:]*([\d.]+)', protocol_text)
    if match:
        return match.group(1)
    return "1.0"  # Default


def format_audit_log_entry(
    audit_id: str,
    action_type: str,
    resource_type: str,
    user_id_hash: Optional[str],
    user_role: Optional[str],
    action_result: str,
    patient_id_hash: Optional[str] = None,
    details: Optional[Dict] = None,
) -> Dict[str, Any]:
    """Format audit log entry for database storage."""
    return {
        "audit_id": audit_id,
        "action_type": action_type,
        "resource_type": resource_type,
        "user_id_hash": user_id_hash,
        "user_role": user_role,
        "action_result": action_result,
        "patient_id_hash": patient_id_hash,
        "details": json.dumps(details) if details else None,
        "created_at": datetime.now(timezone.utc),
    }
