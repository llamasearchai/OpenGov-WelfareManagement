"""Database management for OpenGov-WelfareManagement."""

from pathlib import Path

from sqlite_utils import Database

from ..core.config import get_settings


class DatabaseManager:
    """Manages SQLite database operations for OpenGov-WelfareManagement."""

    def __init__(self, db_path: str | None = None):
        """Initialize database manager."""
        settings = get_settings()
        self.db_path = db_path or settings.database_url.replace("sqlite:///", "")

        # Ensure database directory exists
        db_dir = Path(self.db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)

        self.db = Database(self.db_path)

    def initialize(self, drop_existing: bool = False) -> None:
        """Initialize the database with schema."""
        if drop_existing and Path(self.db_path).exists():
            Path(self.db_path).unlink()

        # Create investigations table
        self.db["investigations"].create({
            "id": str,
            "case_number": str,
            "status": str,
            "priority": str,
            "assigned_investigator": str,
            "subject_name": str,
            "description": str,
            "created_at": str,
            "updated_at": str
        }, pk="id", if_not_exists=True)

        # Create findings table
        self.db["findings"].create({
            "id": str,
            "investigation_id": str,
            "title": str,
            "content": str,
            "severity": str,
            "category": str,
            "evidence_references": str,  # JSON string
            "created_at": str,
            "updated_at": str
        }, pk="id", if_not_exists=True)

        # Create indexes for better performance
        self.db["investigations"].create_index(["case_number"], unique=True, if_not_exists=True)
        self.db["investigations"].create_index(["status"], if_not_exists=True)
        self.db["investigations"].create_index(["priority"], if_not_exists=True)
        self.db["findings"].create_index(["investigation_id"], if_not_exists=True)
        self.db["findings"].create_index(["severity"], if_not_exists=True)

        print(f"Database initialized at {self.db_path}")

    def seed_sample_data(self) -> None:
        """Seed database with sample data."""
        import json

        # Add sample investigations
        self.db["investigations"].insert_all([
            {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "case_number": "CASE-2024-000001",
                "status": "open",
                "priority": "high",
                "assigned_investigator": "Detective Smith",
                "subject_name": "John Doe",
                "description": "Investigation into alleged welfare benefit fraud involving multiple false claims over 18-month period.",
                "created_at": "2024-01-15T10:00:00",
                "updated_at": "2024-01-15T10:00:00"
            },
            {
                "id": "550e8400-e29b-41d4-a716-446655440001",
                "case_number": "CASE-2024-000002",
                "status": "in_progress",
                "priority": "medium",
                "assigned_investigator": "Investigator Johnson",
                "subject_name": "Jane Smith",
                "description": "Review of suspicious medical expense claims that exceed reasonable thresholds.",
                "created_at": "2024-01-16T14:30:00",
                "updated_at": "2024-01-16T14:30:00"
            }
        ])

        # Add sample findings
        self.db["findings"].insert_all([
            {
                "id": "660e8400-e29b-41d4-a716-446655440000",
                "investigation_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Multiple Address Discrepancies",
                "content": "Subject has claimed benefits at three different addresses within six months, all while maintaining employment records at a fourth location.",
                "severity": "high",
                "category": "address_fraud",
                "evidence_references": json.dumps(["DOC-2024-001", "ADDR-VER-001"]),
                "created_at": "2024-01-15T11:00:00",
                "updated_at": "2024-01-15T11:00:00"
            },
            {
                "id": "660e8400-e29b-41d4-a716-446655440001",
                "investigation_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Income Underreporting",
                "content": "Tax records indicate income 40% higher than reported on benefit applications.",
                "severity": "critical",
                "category": "income_fraud",
                "evidence_references": json.dumps(["TAX-2023-ABC", "EMP-VER-002"]),
                "created_at": "2024-01-15T12:00:00",
                "updated_at": "2024-01-15T12:00:00"
            }
        ])

        print("Sample data seeded")

    def migrate(self) -> None:
        """Run database migrations."""
        try:
            # Add new columns to investigations if needed
            self.db["investigations"].add_column("subject_name", str, if_column_not_exists=True)
            self.db["investigations"].add_column("priority", str, default="medium", if_column_not_exists=True)

            # Add new columns to findings if needed
            self.db["findings"].add_column("category", str, default="general", if_column_not_exists=True)
            self.db["findings"].add_column("evidence_references", str, default="[]", if_column_not_exists=True)

            print("Database migrations completed")
        except Exception as e:
            print(f"Migration note: {e}")