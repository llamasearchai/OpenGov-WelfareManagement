"""Tests for data models."""

import pytest
from datetime import datetime
from pydantic import ValidationError

from opengovwelfaremanagement.models.item import (
    Investigation,
    InvestigationStatus,
    PriorityLevel,
    Finding,
)


class TestInvestigation:
    """Test Investigation model."""

    def test_investigation_creation(self):
        """Test creating a valid investigation."""
        investigation = Investigation(
            case_number="CASE-2024-000001",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.HIGH,
            assigned_investigator="Detective Smith",
            subject_name="John Doe",
            description="Test investigation description that is long enough",
        )
        assert investigation.case_number == "CASE-2024-000001"
        assert investigation.status == InvestigationStatus.OPEN
        assert investigation.priority == PriorityLevel.HIGH
        assert investigation.id is not None

    def test_investigation_defaults(self):
        """Test investigation with default values."""
        investigation = Investigation(
            case_number="CASE-2024-000002",
            assigned_investigator="Investigator Johnson",
            subject_name="Jane Smith",
            description="Another test investigation with adequate description length",
        )
        assert investigation.status == InvestigationStatus.OPEN
        assert investigation.priority == PriorityLevel.MEDIUM
        assert investigation.findings == []

    def test_investigation_validation_case_number(self):
        """Test case number format validation."""
        with pytest.raises(ValidationError):
            Investigation(
                case_number="INVALID",  # Wrong format
                status=InvestigationStatus.OPEN,
                priority=PriorityLevel.HIGH,
                assigned_investigator="Detective",
                subject_name="Test Subject",
                description="Test description that is long enough to pass validation",
            )

    def test_investigation_validation_short_description(self):
        """Test description length validation."""
        with pytest.raises(ValidationError):
            Investigation(
                case_number="CASE-2024-000003",
                status=InvestigationStatus.OPEN,
                priority=PriorityLevel.HIGH,
                assigned_investigator="Detective",
                subject_name="Test",
                description="Too short",  # Less than 10 chars
            )


class TestFinding:
    """Test Finding model."""

    def test_finding_creation(self):
        """Test creating a valid finding."""
        import uuid
        investigation_id = uuid.uuid4()
        
        finding = Finding(
            investigation_id=investigation_id,
            title="Address Discrepancy Found",
            content="Multiple addresses found in the records which need investigation",
            severity="high",
            category="address_fraud",
        )
        assert finding.investigation_id == investigation_id
        assert finding.title == "Address Discrepancy Found"
        assert finding.severity == "high"
        assert finding.id is not None

    def test_finding_with_evidence(self):
        """Test finding with evidence references."""
        import uuid
        investigation_id = uuid.uuid4()
        
        finding = Finding(
            investigation_id=investigation_id,
            title="Income Fraud Detected",
            content="Unreported income discovered through tax records cross-check",
            severity="critical",
            category="income_fraud",
            evidence_references=["DOC-001", "TAX-2023"],
        )
        assert finding.evidence_references == ["DOC-001", "TAX-2023"]

    def test_finding_defaults(self):
        """Test finding default values."""
        import uuid
        investigation_id = uuid.uuid4()
        
        finding = Finding(
            investigation_id=investigation_id,
            title="General Finding Title Here",
            content="This is a general finding with enough content to pass validation rules",
        )
        assert finding.severity == "medium"
        assert finding.category == "general"
        assert finding.evidence_references == []


class TestEnums:
    """Test enumeration values."""

    def test_investigation_status_enum(self):
        """Test investigation status values."""
        assert InvestigationStatus.OPEN == "open"
        assert InvestigationStatus.IN_PROGRESS == "in_progress"
        assert InvestigationStatus.UNDER_REVIEW == "under_review"
        assert InvestigationStatus.CLOSED == "closed"
        assert InvestigationStatus.ARCHIVED == "archived"

    def test_priority_level_enum(self):
        """Test priority level values."""
        assert PriorityLevel.LOW == "low"
        assert PriorityLevel.MEDIUM == "medium"
        assert PriorityLevel.HIGH == "high"
        assert PriorityLevel.CRITICAL == "critical"
