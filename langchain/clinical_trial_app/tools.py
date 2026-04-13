"""
Tool definitions for LangChain agents.
These are the actual functions agents call to perform actions.
"""

import json
from typing import Dict, List, Any, Optional
import structlog
from datetime import datetime, timezone
from utils import (
    hash_patient_id,
    validate_lab_value,
    normalize_lab_result,
    score_criterion_match,
)

logger = structlog.get_logger(__name__)


# ============ Protocol Parser Tools ============

def extract_protocol_pdf(file_path: str) -> str:
    """
    Extract text from protocol PDF.
    
    Args:
        file_path: Path to protocol PDF file
        
    Returns:
        Extracted protocol text
    """
    try:
        import PyPDF2
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        logger.error("pdf_extraction_failed", file_path=file_path, error=str(e))
        raise


def search_protocols(query_text: str, vectorstore=None) -> List[Dict[str, Any]]:
    """
    Semantic search for similar protocols in Pinecone.
    
    Args:
        query_text: Search query
        vectorstore: Pinecone vectorstore instance
        
    Returns:
        List of similar protocols with similarity scores
    """
    if not vectorstore:
        logger.warning("vectorstore_not_available")
        return []
    
    # This would use actual Pinecone search
    results = vectorstore.similarity_search_with_score(query_text, k=5)
    
    return [
        {
            "protocol_id": doc.metadata.get("trial_id"),
            "similarity_score": float(score),
            "content_preview": doc.page_content[:200],
        }
        for doc, score in results
    ]


def store_protocol(trial_id: str, criteria_json: Dict[str, Any]) -> Dict[str, Any]:
    """
    Store parsed protocol in database and vector store.
    
    Args:
        trial_id: Trial identifier
        criteria_json: Parsed criteria in JSON format
        
    Returns:
        Success confirmation with storage info
    """
    # In production, this would persist to DB + Pinecone
    return {
        "trial_id": trial_id,
        "storage_status": "success",
        "criteria_count": len(criteria_json.get("inclusion", [])) + len(criteria_json.get("exclusion", [])),
        "indexed_at": datetime.now(timezone.utc).isoformat(),
    }


# ============ Patient Matcher Tools ============

def lookup_patient_record(patient_id: str, use_mock: bool = True) -> Dict[str, Any]:
    """
    Fetch patient clinical record from EHR.
    
    Args:
        patient_id: Patient identifier
        use_mock: Use mock data for MVP testing
        
    Returns:
        Patient clinical data in FHIR format
    """
    patient_id_hash = hash_patient_id(patient_id)
    
    if use_mock:
        # Mock patient data for MVP
        return {
            "patient_id_hash": patient_id_hash,
            "age": 68,
            "gender": "Male",
            "diagnoses": [
                {"code": "E11", "display": "Type 2 Diabetes Mellitus"},
                {"code": "I10", "display": "Essential Hypertension"},
            ],
            "medications": [
                {"code": "N02AB01", "display": "Metformin"},
                {"code": "C09AA02", "display": "Lisinopril"},
            ],
            "allergies": [],
            "last_vitals": {
                "systolic_bp": 135,
                "diastolic_bp": 85,
                "heart_rate": 72,
            },
            "last_labs": None,
        }
    
    # Real EHR API call would go here
    # Example: GET /fhir/Patient/{patient_id}
    logger.info("lookup_patient_called", patient_id_hash=patient_id_hash)
    
    return {
        "patient_id_hash": patient_id_hash,
        "error": "EHR integration not yet configured",
    }


def query_lab_results(
    patient_id: str,
    test_name: str,
    days_back: int = 30,
    use_mock: bool = True,
) -> List[Dict[str, Any]]:
    """
    Query patient lab results.
    
    Args:
        patient_id: Patient identifier
        test_name: Lab test name (e.g., "HbA1c", "eGFR", "Creatinine")
        days_back: Look back period in days
        use_mock: Use mock data for MVP
        
    Returns:
        List of lab results with dates and values
    """
    patient_id_hash = hash_patient_id(patient_id)
    
    if use_mock:
        # Mock lab data
        mock_labs = {
            "HbA1c": [{"date": "2026-04-05", "value": 6.8, "unit": "%", "ref_range": {"min": 0, "max": 5.7}}],
            "eGFR": [{"date": "2026-04-05", "value": 45, "unit": "mL/min", "ref_range": {"min": 60, "max": 120}}],
            "Creatinine": [{"date": "2026-04-05", "value": 1.2, "unit": "mg/dL", "ref_range": {"min": 0.7, "max": 1.3}}],
        }
        return mock_labs.get(test_name, [])
    
    logger.info("lab_query", patient_id_hash=patient_id_hash, test_name=test_name, days_back=days_back)
    
    # Real EHR API call: GET /fhir/Observation?subject={patient_id}&code={test_code}
    return []


def lookup_diagnosis(patient_id: str, icd_code: Optional[str] = None, use_mock: bool = True) -> Dict[str, Any]:
    """
    Look up patient diagnosis by ICD code.
    
    Args:
        patient_id: Patient identifier
        icd_code: ICD-10 code (e.g., "E11")
        use_mock: Use mock data
        
    Returns:
        Diagnosis info
    """
    patient_id_hash = hash_patient_id(patient_id)
    
    if use_mock and icd_code == "E11":
        return {
            "patient_id_hash": patient_id_hash,
            "code": "E11",
            "display": "Type 2 Diabetes Mellitus",
            "status": "active",
            "onset_date": "2015-06-01",
        }
    
    logger.info("diagnosis_lookup", patient_id_hash=patient_id_hash, icd_code=icd_code)
    
    return {"found": False}


def evaluate_criterion(
    patient_id: str,
    criterion: Dict[str, Any],
    patient_record: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Evaluate if patient meets a single eligibility criterion.
    
    Args:
        patient_id: Patient identifier
        criterion: Criterion definition with type and requirement
        patient_record: Patient clinical data
        
    Returns:
        Evaluation result with met/not_met status and evidence
    """
    patient_id_hash = hash_patient_id(patient_id)
    
    criterion_type = criterion.get("type")
    requirement = criterion.get("requirement")
    
    if criterion_type == "demographic":
        # Age check example
        if "age" in requirement.lower():
            patient_age = patient_record.get("age") if patient_record else 68
            # Parse age range from requirement
            result = score_criterion_match(
                patient_value=patient_age,
                criterion_requirement=requirement,
                criterion_type=criterion_type,
            )
            return result
    
    elif criterion_type == "lab_based":
        # Lab value check
        result = score_criterion_match(
            patient_value="lab_value",
            criterion_requirement=requirement,
            criterion_type=criterion_type,
        )
        return result
    
    elif criterion_type == "diagnosis_based":
        # Diagnosis check
        result = score_criterion_match(
            patient_value="diagnosis_found",
            criterion_requirement=requirement,
            criterion_type=criterion_type,
        )
        return result
    
    return {
        "met": False,
        "evidence": f"Unknown criterion type: {criterion_type}",
        "confidence": 0.0,
    }


def store_screening_result(result_json: Dict[str, Any]) -> Dict[str, Any]:
    """
    Persist screening result to database.
    
    Args:
        result_json: Screening result structure
        
    Returns:
        Database storage confirmation
    """
    # In production, insert into PatientScreening table
    timestamp = datetime.now(timezone.utc)
    
    return {
        "record_id": f"SCR-{timestamp.timestamp()}",
        "timestamp": timestamp.isoformat(),
        "status": "stored",
    }


# ============ Compliance Monitoring Tools ============

def fetch_patient_updates(patient_id_hash: str, hours_back: int = 6) -> Dict[str, Any]:
    """
    Fetch recent patient data updates.
    
    Args:
        patient_id_hash: Hashed patient ID
        hours_back: Look back period in hours
        
    Returns:
        Recent clinical updates
    """
    return {
        "patient_id_hash": patient_id_hash,
        "last_update": datetime.now(timezone.utc).isoformat(),
        "new_labs": [],
        "new_medications": [],
        "new_vitals": [],
    }


def get_compliance_rules(trial_id: str) -> Dict[str, Any]:
    """
    Fetch compliance and contraindication rules for trial.
    
    Args:
        trial_id: Trial identifier
        
    Returns:
        Compliance rules in DSL format
    """
    return {
        "trial_id": trial_id,
        "rules": [
            {
                "rule_id": "RULE-001",
                "description": "Severe renal impairment exclusion",
                "condition": "eGFR < 30",
                "action": "ESCALATE",
                "severity": "HIGH",
            }
        ],
    }


def alert_escalation(
    patient_id_hash: str,
    deviation_description: str,
    severity: str,
    escalated_to: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Generate and route compliance alert.
    
    Args:
        patient_id_hash: Hashed patient ID
        deviation_description: Description of deviation
        severity: Alert severity (LOW, MEDIUM, HIGH, CRITICAL)
        escalated_to: User/team to escalate to
        
    Returns:
        Alert creation confirmation
    """
    ticket_id = f"ALERT-{datetime.now(timezone.utc).timestamp()}"
    
    logger.info(
        "alert_escalation",
        ticket_id=ticket_id,
        patient_id_hash=patient_id_hash,
        severity=severity,
        deviation=deviation_description,
    )
    
    return {
        "ticket_id": ticket_id,
        "status": "escalated",
        "routing": escalated_to or "default_coordinator",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
