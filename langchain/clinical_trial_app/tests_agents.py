"""
Test suite for clinical trial agents.
Tests protocol parsing, patient matching, and compliance monitoring.

Run: pytest tests/test_agents.py -v
"""

import pytest
import asyncio
from datetime import datetime, timezone
from agents import ProtocolParserAgent, PatientMatcherAgent, ComplianceMonitorAgent
from utils import hash_patient_id, generate_audit_id


class TestProtocolParserAgent:
    """Test protocol parsing agent."""
    
    @pytest.fixture
    def parser(self):
        """Initialize parser agent."""
        return ProtocolParserAgent()
    
    @pytest.mark.asyncio
    async def test_parse_valid_protocol(self, parser):
        """Test parsing a valid protocol."""
        sample_protocol = """
        TRIAL PROTOCOL: Test Study
        Version: 1.0
        
        INCLUSION CRITERIA:
        1. Age 18-75
        2. Type 2 Diabetes
        3. HbA1c < 10%
        
        EXCLUSION CRITERIA:
        1. Kidney disease
        2. Pregnancy
        """
        
        result = await parser.parse_protocol(sample_protocol, "TRIAL-TEST-001")
        
        assert result["status"] == "success"
        assert result["trial_id"] == "TRIAL-TEST-001"
        assert "criteria" in result
        assert "audit_id" in result
        assert result["audit_id"].startswith("AUD-")
    
    @pytest.mark.asyncio
    async def test_parse_protocol_error_handling(self, parser):
        """Test error handling for malformed protocol."""
        result = await parser.parse_protocol("", "TRIAL-BAD-001")
        
        # Should handle gracefully (may return success with empty criteria or failure)
        assert result["trial_id"] == "TRIAL-BAD-001"


class TestPatientMatcherAgent:
    """Test patient matching agent."""
    
    @pytest.fixture
    def matcher(self):
        """Initialize matcher agent."""
        return PatientMatcherAgent()
    
    @pytest.mark.asyncio
    async def test_screen_eligible_patient(self, matcher):
        """Test screening a patient that meets criteria."""
        criteria = [
            {
                "criterion": "Age 18-75",
                "type": "demographic",
                "requirement": "Age between 18 and 75"
            },
            {
                "criterion": "Type 2 Diabetes",
                "type": "diagnosis_based",
                "requirement": "ICD-10 code E11"
            }
        ]
        
        result = await matcher.screen_patient(
            patient_id="PATIENT-001",
            trial_id="TRIAL-TEST-001",
            criteria=criteria,
            screened_by="USER-001"
        )
        
        assert result["status"] == "success"
        assert result["trial_id"] == "TRIAL-TEST-001"
        assert "screening" in result
        assert "eligibility_score" in result["screening"]
        assert "recommendation" in result["screening"]
        assert 0 <= result["screening"]["eligibility_score"] <= 100
        assert result["screening"]["recommendation"] in ["ELIGIBLE", "INELIGIBLE", "REVIEW"]
    
    @pytest.mark.asyncio
    async def test_patient_id_hashing(self):
        """Test that patient IDs are properly hashed."""
        patient_id = "PATIENT-12345"
        hashed1 = hash_patient_id(patient_id)
        hashed2 = hash_patient_id(patient_id)
        
        # Should be deterministic (same input = same hash)
        assert hashed1 == hashed2
        
        # Should be different input = different hash
        different_hash = hash_patient_id("PATIENT-99999")
        assert different_hash != hashed1
        
        # Should be 64 chars (SHA256)
        assert len(hashed1) == 64


class TestComplianceMonitorAgent:
    """Test compliance monitoring agent."""
    
    @pytest.fixture
    def monitor(self):
        """Initialize compliance monitor agent."""
        return ComplianceMonitorAgent()
    
    @pytest.mark.asyncio
    async def test_monitor_compliant_patient(self, monitor):
        """Test monitoring a patient in compliance."""
        criteria = [
            {
                "criterion": "eGFR >= 30",
                "type": "lab_based",
                "requirement": "Kidney function must be ≥30"
            }
        ]
        
        patient_id_hash = hash_patient_id("PATIENT-001")
        
        result = await monitor.monitor_patient(
            patient_id_hash=patient_id_hash,
            trial_id="TRIAL-TEST-001",
            enrollment_criteria=criteria
        )
        
        assert result["status"] == "success"
        assert result["trial_id"] == "TRIAL-TEST-001"
        assert "report" in result
        assert "overall_status" in result["report"]


class TestUtilityFunctions:
    """Test utility functions."""
    
    def test_generate_audit_id(self):
        """Test audit ID generation."""
        audit_id = generate_audit_id()
        
        assert audit_id.startswith("AUD-")
        parts = audit_id.split("-")
        assert len(parts) == 3
        
        # Date format YYYYMMDD
        date_part = parts[1]
        assert len(date_part) == 8
        assert date_part.isdigit()
    
    def test_hash_patient_id(self):
        """Test patient ID hashing."""
        patient_id = "MRN-123456"
        hashed = hash_patient_id(patient_id)
        
        # Should be 64 char SHA256 hash
        assert len(hashed) == 64
        assert all(c in "0123456789abcdef" for c in hashed)
    
    def test_hash_consistency(self):
        """Test that hashing is deterministic."""
        patient_id = "PATIENT-789"
        
        # Multiple calls should produce same result
        hashes = [hash_patient_id(patient_id) for _ in range(5)]
        
        assert all(h == hashes[0] for h in hashes)


# Integration Tests

@pytest.mark.integration
class TestEndToEndWorkflow:
    """Test complete workflow: parse → screen → monitor."""
    
    @pytest.mark.asyncio
    async def test_complete_trial_workflow(self):
        """Test complete workflow from protocol to patient monitoring."""
        # Initialize agents
        parser = ProtocolParserAgent()
        matcher = PatientMatcherAgent()
        monitor = ComplianceMonitorAgent()
        
        # Step 1: Parse protocol
        protocol = """
        TYPE 2 DIABETES TRIAL 
        
        INCLUSION:
        - Age 18-75
        - Diagnosed Type 2 Diabetes
        - HbA1c < 10%
        
        EXCLUSION:
        - Severe kidney disease (eGFR < 30)
        """
        
        parsed = await parser.parse_protocol(protocol, "TRIAL-WORKFLOW-001")
        assert parsed["status"] == "success"
        
        # Step 2: Screen patient
        screened = await matcher.screen_patient(
            "PAT-001",
            "TRIAL-WORKFLOW-001",
            parsed["criteria"].get("inclusion_criteria", []),
        )
        assert screened["status"] == "success"
        
        # Step 3: Monitor compliance
        patient_hash = hash_patient_id("PAT-001")
        monitored = await monitor.monitor_patient(
            patient_hash,
            "TRIAL-WORKFLOW-001",
            parsed["criteria"].get("inclusion_criteria", [])
        )
        assert monitored["status"] == "success"
        
        # Verify audit trail was created
        assert parsed["audit_id"].startswith("AUD-")
        assert screened["audit_id"].startswith("AUD-")
        assert monitored["audit_id"].startswith("AUD-")


# Performance Tests

@pytest.mark.performance
class TestPerformance:
    """Test performance characteristics."""
    
    @pytest.mark.asyncio
    async def test_protocol_parsing_time(self):
        """Test that protocol parsing completes in reasonable time."""
        parser = ProtocolParserAgent()
        
        protocol = "Sample protocol " * 1000  # ~16KB
        
        import time
        start = time.time()
        result = await parser.parse_protocol(protocol, "TRIAL-PERF-001")
        elapsed = time.time() - start
        
        # Should complete in < 30 seconds (LLM call)
        assert elapsed < 30
        assert result["status"] == "success"
    
    @pytest.mark.asyncio
    async def test_patient_screening_time(self):
        """Test that patient screening completes in reasonable time."""
        matcher = PatientMatcherAgent()
        
        criteria = [
            {"criterion": f"Criterion {i}", "type": "demographic"}
            for i in range(10)
        ]
        
        import time
        start = time.time()
        result = await matcher.screen_patient("PAT-PERF", "TRIAL-PERF", criteria)
        elapsed = time.time() - start
        
        # Should complete in < 30 seconds
        assert elapsed < 30
        assert result["status"] == "success"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
