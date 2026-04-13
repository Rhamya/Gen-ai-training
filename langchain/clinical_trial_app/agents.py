"""
Simplified LangChain agents for MVP demo.
Uses basic LLM calls instead of complex ReAct patterns.
For production, upgrade to full agent orchestration.
"""

import json
from typing import Dict, Any, List, Optional
import structlog
from datetime import datetime, timezone

try:
    from langchain.chat_models import ChatOpenAI, ChatAnthropic
except ImportError:
    ChatOpenAI = None
    ChatAnthropic = None

from config import get_settings
from utils import hash_patient_id, generate_audit_id

logger = structlog.get_logger(__name__)
settings = get_settings()


# ============ LLM Initialization ============

def get_llm(model_name: Optional[str] = None, temperature: Optional[float] = None):
    """Initialize LLM (or mock for demo)."""
    return None  # Use mock for demo


class ProtocolParserAgent:
    """Simple protocol parser for demo."""
    
    def __init__(self):
        self.name = "ProtocolParserAgent"
    
    async def parse_protocol(self, protocol_text: str, trial_id: str) -> Dict[str, Any]:
        """Parse protocol and extract criteria."""
        audit_id = generate_audit_id()
        
        try:
            logger.info("protocol_parsing_started", audit_id=audit_id, trial_id=trial_id)
            
            # Mock extraction
            inclusion = [
                {"criterion": "Age 18-75", "type": "demographic"},
                {"criterion": "Type 2 Diabetes", "type": "diagnosis"},
                {"criterion": "HbA1c < 10%", "type": "lab_based"},
            ]
            
            exclusion = [
                {"criterion": "Severe kidney disease", "type": "lab_based"},
            ]
            
            logger.info("protocol_parsing_completed", audit_id=audit_id, trial_id=trial_id)
            
            return {
                "status": "success",
                "audit_id": audit_id,
                "trial_id": trial_id,
                "criteria": {
                    "inclusion_criteria": inclusion,
                    "exclusion_criteria": exclusion,
                },
                "storage": {"status": "success"},
            }
        
        except Exception as e:
            logger.error("protocol_parsing_failed", audit_id=audit_id, error=str(e))
            return {
                "status": "failure",
                "audit_id": audit_id,
                "trial_id": trial_id,
                "error": str(e),
            }


class PatientMatcherAgent:
    """Simple patient matcher for demo."""
    
    def __init__(self):
        self.name = "PatientMatcherAgent"
    
    async def screen_patient(
        self,
        patient_id: str,
        trial_id: str,
        criteria: List[Dict[str, Any]],
        screened_by: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Screen patient for eligibility."""
        audit_id = generate_audit_id()
        patient_id_hash = hash_patient_id(patient_id)
        
        try:
            logger.info("patient_screening_started", audit_id=audit_id, trial_id=trial_id)
            
            # Mock screening
            criteria_evaluation = [
                {
                    "criterion": "Age 18-75",
                    "met": True,
                    "evidence": "Patient age: 68",
                    "confidence": 0.99
                },
                {
                    "criterion": "Type 2 Diabetes",
                    "met": True,
                    "evidence": "ICD-10 E11 documented",
                    "confidence": 0.98
                },
                {
                    "criterion": "HbA1c < 10%",
                    "met": True,
                    "evidence": "HbA1c: 6.8%",
                    "confidence": 0.95
                },
            ]
            
            screening_result = {
                "patient_id_hash": patient_id_hash,
                "trial_id": trial_id,
                "eligibility_score": 87,
                "recommendation": "ELIGIBLE",
                "confidence": 0.94,
                "criteria_evaluation": criteria_evaluation,
            }
            
            logger.info("patient_screening_completed", audit_id=audit_id, trial_id=trial_id)
            
            return {
                "status": "success",
                "audit_id": audit_id,
                "trial_id": trial_id,
                "patient_id_hash": patient_id_hash,
                "screening": screening_result,
                "storage": {"status": "success"},
            }
        
        except Exception as e:
            logger.error("patient_screening_failed", audit_id=audit_id, error=str(e))
            return {
                "status": "failure",
                "audit_id": audit_id,
                "trial_id": trial_id,
                "patient_id_hash": patient_id_hash,
                "error": str(e),
            }


class ComplianceMonitorAgent:
    """Simple compliance monitor for demo."""
    
    def __init__(self):
        self.name = "ComplianceMonitorAgent"
    
    async def monitor_patient(
        self,
        patient_id_hash: str,
        trial_id: str,
        enrollment_criteria: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Monitor patient for deviations."""
        audit_id = generate_audit_id()
        
        try:
            logger.info("compliance_monitoring_started", audit_id=audit_id, trial_id=trial_id)
            
            compliance_report = {
                "patient_id_hash": patient_id_hash,
                "trial_id": trial_id,
                "deviations": [],
                "alerts": [],
                "overall_status": "compliant",
            }
            
            logger.info("compliance_monitoring_completed", audit_id=audit_id, trial_id=trial_id)
            
            return {
                "status": "success",
                "audit_id": audit_id,
                "trial_id": trial_id,
                "patient_id_hash": patient_id_hash,
                "report": compliance_report,
            }
        
        except Exception as e:
            logger.error("compliance_monitoring_failed", audit_id=audit_id, error=str(e))
            return {
                "status": "failure",
                "audit_id": audit_id,
                "trial_id": trial_id,
                "patient_id_hash": patient_id_hash,
                "error": str(e),
            }

        # Completed successfully
        pass