"""Tests for storage layer."""

import pytest
import tempfile
import os
from datetime import datetime

from opengovwelfaremanagement.storage.item_storage import InvestigationStorage
from opengovwelfaremanagement.models.item import (
    Investigation,
    InvestigationStatus,
    PriorityLevel,
    Finding,
)
from opengovwelfaremanagement.core.database import DatabaseManager


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        db_manager = DatabaseManager(db_path)
        db_manager.initialize()
        yield db_path


class TestInvestigationStorage:
    """Test investigation storage operations."""

    def test_create_investigation(self, temp_db):
        """Test creating an investigation."""
        storage = InvestigationStorage(temp_db)
        investigation = Investigation(
            case_number="CASE-2024-000001",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.HIGH,
            assigned_investigator="Detective Test",
            subject_name="Test Subject",
            description="Test investigation with adequate description length",
        )
        
        created = storage.create_investigation(investigation)
        assert created.case_number == "CASE-2024-000001"
        assert created.id is not None

    def test_get_investigation(self, temp_db):
        """Test retrieving an investigation."""
        storage = InvestigationStorage(temp_db)
        investigation = Investigation(
            case_number="CASE-2024-000002",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.MEDIUM,
            assigned_investigator="Investigator Test",
            subject_name="Test Subject 2",
            description="Another test with enough description text",
        )
        
        created = storage.create_investigation(investigation)
        retrieved = storage.get_investigation(created.id)
        
        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.case_number == "CASE-2024-000002"

    def test_get_nonexistent_investigation(self, temp_db):
        """Test retrieving non-existent investigation."""
        storage = InvestigationStorage(temp_db)
        result = storage.get_investigation("nonexistent-id")
        assert result is None

    def test_update_investigation(self, temp_db):
        """Test updating an investigation."""
        storage = InvestigationStorage(temp_db)
        investigation = Investigation(
            case_number="CASE-2024-000003",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.LOW,
            assigned_investigator="Detective Update",
            subject_name="Update Subject",
            description="Update test with proper length description",
        )
        
        created = storage.create_investigation(investigation)
        created.status = InvestigationStatus.CLOSED
        created.priority = PriorityLevel.HIGH
        
        updated = storage.update_investigation(created.id, created)
        assert updated.status == InvestigationStatus.CLOSED
        assert updated.priority == PriorityLevel.HIGH

    def test_delete_investigation(self, temp_db):
        """Test deleting an investigation."""
        storage = InvestigationStorage(temp_db)
        investigation = Investigation(
            case_number="CASE-2024-000004",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.MEDIUM,
            assigned_investigator="Detective Delete",
            subject_name="Delete Subject",
            description="Delete test with adequate description",
        )
        
        created = storage.create_investigation(investigation)
        result = storage.delete_investigation(created.id)
        
        assert result is True
        assert storage.get_investigation(created.id) is None

    def test_list_investigations(self, temp_db):
        """Test listing investigations."""
        storage = InvestigationStorage(temp_db)
        
        # Create multiple investigations
        for i in range(5):
            investigation = Investigation(
                case_number=f"CASE-2024-{i:06d}",
                status=InvestigationStatus.OPEN,
                priority=PriorityLevel.MEDIUM,
                assigned_investigator=f"Detective {i}",
                subject_name=f"Subject {i}",
                description=f"Test investigation number {i} with adequate length",
            )
            storage.create_investigation(investigation)
        
        # List all
        all_investigations = storage.list_investigations()
        assert len(all_investigations) >= 5
        
        # List with limit
        limited = storage.list_investigations(limit=3)
        assert len(limited) == 3

    def test_search_investigations(self, temp_db):
        """Test searching investigations."""
        storage = InvestigationStorage(temp_db)
        
        # Create test data
        investigation = Investigation(
            case_number="CASE-2024-999999",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.HIGH,
            assigned_investigator="Detective Search",
            subject_name="Searchable Subject",
            description="This investigation contains searchable content and description",
        )
        storage.create_investigation(investigation)
        
        # Search by status
        open_cases = storage.search_investigations(status=InvestigationStatus.OPEN)
        assert len(open_cases) >= 1
        
        # Search by priority
        high_priority = storage.search_investigations(priority=PriorityLevel.HIGH)
        assert len(high_priority) >= 1


class TestFindingStorage:
    """Test finding storage operations."""

    def test_create_finding(self, temp_db):
        """Test creating a finding."""
        storage = InvestigationStorage(temp_db)
        
        # First create an investigation
        investigation = Investigation(
            case_number="CASE-2024-100001",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.MEDIUM,
            assigned_investigator="Detective Finding",
            subject_name="Finding Subject",
            description="Finding test with appropriate description length",
        )
        created_inv = storage.create_investigation(investigation)
        
        # Create a finding
        finding = Finding(
            investigation_id=created_inv.id,
            title="Test Finding Title",
            content="This is a test finding with sufficient content length",
            severity="high",
            category="test_category",
        )
        
        created_finding = storage.create_finding(finding)
        assert created_finding.investigation_id == created_inv.id
        assert created_finding.title == "Test Finding Title"

    def test_get_findings_by_investigation(self, temp_db):
        """Test retrieving findings for an investigation."""
        storage = InvestigationStorage(temp_db)
        
        # Create investigation
        investigation = Investigation(
            case_number="CASE-2024-100002",
            status=InvestigationStatus.OPEN,
            priority=PriorityLevel.MEDIUM,
            assigned_investigator="Detective Multiple",
            subject_name="Multiple Findings",
            description="Multiple findings test with proper description",
        )
        created_inv = storage.create_investigation(investigation)
        
        # Create multiple findings
        for i in range(3):
            finding = Finding(
                investigation_id=created_inv.id,
                title=f"Finding {i} With Title",
                content=f"Content for finding {i} with adequate length description",
                severity="medium",
                category="test",
            )
            storage.create_finding(finding)
        
        # Retrieve findings
        findings = storage.get_findings_by_investigation(created_inv.id)
        assert len(findings) >= 3
