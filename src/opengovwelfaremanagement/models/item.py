"""Data models for OpenGov-WelfareManagement."""

from datetime import UTC, datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class InvestigationStatus(str, Enum):
    """Investigation status enumeration."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    UNDER_REVIEW = "under_review"
    CLOSED = "closed"
    ARCHIVED = "archived"


class PriorityLevel(str, Enum):
    """Investigation priority levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InvestigationBase(BaseModel):
    """Base model for Investigation."""

    case_number: str = Field(..., pattern=r'^CASE-\d{4}-\d{6}$', description="Case number in format CASE-YYYY-NNNNNN")
    status: InvestigationStatus = Field(default=InvestigationStatus.OPEN, description="Investigation status")
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM, description="Investigation priority")
    assigned_investigator: str = Field(..., min_length=2, max_length=100, description="Assigned investigator name")
    subject_name: str = Field(..., min_length=2, max_length=200, description="Subject of investigation")
    description: str = Field(..., min_length=10, max_length=5000, description="Investigation description")
    findings: list["Finding"] = Field(default_factory=list, description="Associated findings")


class InvestigationCreate(InvestigationBase):
    """Model for creating new Investigation."""


class Investigation(InvestigationBase):
    """Complete Investigation model."""

    id: UUID = Field(default_factory=uuid4, description="Unique database identifier")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), description="Creation timestamp")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC), description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)


class FindingBase(BaseModel):
    """Base model for Finding."""

    investigation_id: UUID = Field(..., description="Associated investigation ID")
    title: str = Field(..., min_length=5, max_length=200, description="Finding title")
    content: str = Field(..., min_length=10, max_length=10000, description="Finding content")
    severity: str = Field(default="medium", pattern=r"^(low|medium|high|critical)$", description="Finding severity")
    category: str = Field(default="general", description="Finding category")
    evidence_references: list[str] = Field(default_factory=list, description="Evidence references")


class FindingCreate(FindingBase):
    """Model for creating new Finding."""


class Finding(FindingBase):
    """Complete Finding model."""

    id: UUID = Field(default_factory=uuid4, description="Unique database identifier")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), description="Creation timestamp")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC), description="Last update timestamp")

    class Config:
        from_attributes = True


class CaseSummary(BaseModel):
    """Summary model for case overview."""

    total_investigations: int = Field(default=0, description="Total number of investigations")
    open_investigations: int = Field(default=0, description="Number of open investigations")
    critical_findings: int = Field(default=0, description="Number of critical findings")
    recent_activity: list[dict] = Field(default_factory=list, description="Recent case activity")


# Generic Item models for API compatibility
class ItemCreate(BaseModel):
    """Model for creating generic items."""

    name: str = Field(..., min_length=1, max_length=200, description="Item name")
    description: str = Field(..., min_length=1, max_length=1000, description="Item description")


class Item(ItemCreate):
    """Complete Item model."""

    id: str = Field(..., description="Unique item identifier")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")

    model_config = ConfigDict(from_attributes=True)