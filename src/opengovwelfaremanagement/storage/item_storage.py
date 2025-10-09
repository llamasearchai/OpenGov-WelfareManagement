"""Storage layer for OpenGov-WelfareManagement."""

import json

import structlog
from sqlite_utils import Database

from ..core.config import get_settings
from ..models.item import Finding, FindingCreate, Investigation, InvestigationCreate

logger = structlog.get_logger(__name__)


class InvestigationStorage:
    """Storage operations for OpenGov-WelfareManagement investigations."""

    def __init__(self, db_path: str | None = None):
        """Initialize investigation storage."""
        settings = get_settings()
        self.db_path = db_path or settings.database_url.replace("sqlite:///", "")
        self.db = Database(self.db_path)

    def create_investigation(self, investigation: InvestigationCreate) -> Investigation:
        """Create a new investigation."""
        from datetime import datetime
        from uuid import uuid4
        
        # Generate ID if not present
        inv_id = str(uuid4())
        now = datetime.now().isoformat()
        
        investigation_dict = investigation.dict(exclude={"findings"})
        investigation_dict["id"] = inv_id
        investigation_dict["created_at"] = now
        investigation_dict["updated_at"] = now

        self.db["investigations"].insert(investigation_dict)

        # Return as Investigation object (without findings initially)
        return Investigation(**{**investigation_dict, "findings": []})

    def get_investigation(self, investigation_id: str) -> Investigation | None:
        """Get an investigation by ID."""
        try:
            # Convert UUID to string if needed
            id_str = str(investigation_id)
            # Use parameterized query to prevent SQL injection
            query = "SELECT * FROM investigations WHERE id = ?"
            row = self.db.execute(query, [id_str]).fetchone()
            if row:
                return self._row_to_investigation(dict(row))
        except Exception as e:
            logger.error("Failed to get investigation", investigation_id=investigation_id, error=str(e))
        return None

    def list_investigations(self, limit: int = 100, offset: int = 0) -> list[Investigation]:
        """List investigations with pagination."""
        try:
            # Use parameterized query for pagination
            query = "SELECT * FROM investigations ORDER BY created_at DESC LIMIT ? OFFSET ?"
            rows = self.db.execute(query, [limit, offset]).fetchall()
            return [self._row_to_investigation(dict(row)) for row in rows]
        except Exception as e:
            logger.error("Failed to list investigations", limit=limit, offset=offset, error=str(e))
            return []

    def update_investigation(self, investigation_id: str, updates) -> Investigation:
        """Update an investigation."""
        from datetime import datetime
        
        # Handle both dict and Investigation object
        if hasattr(updates, 'dict'):
            updates_dict = updates.dict(exclude={"id", "created_at", "findings"})
        else:
            updates_dict = dict(updates) if isinstance(updates, dict) else {}
        
        updates_dict["updated_at"] = datetime.now().isoformat()
        id_str = str(investigation_id)
        
        # Update the record
        self.db["investigations"].update(id_str, updates_dict)
        
        # Return updated investigation
        return self.get_investigation(id_str)

    def delete_investigation(self, investigation_id: str) -> bool:
        """Delete an investigation."""
        try:
            id_str = str(investigation_id)
            # Also delete associated findings
            self.db["findings"].delete_where("investigation_id = ?", [id_str])
            # Delete the investigation
            self.db["investigations"].delete_where("id = ?", [id_str])
            return True
        except Exception as e:
            logger.error("Failed to delete investigation", investigation_id=investigation_id, error=str(e))
            return False

    def search_investigations(self, query: str | None = None, **filters) -> list[Investigation]:
        """Search investigations using filters or full-text search."""
        try:
            # Build WHERE clause from filters
            where_parts = []
            params = []
            
            for key, value in filters.items():
                if value is not None:
                    where_parts.append(f"{key} = ?")
                    params.append(str(value))
            
            if where_parts:
                where_clause = " AND ".join(where_parts)
                sql = f"SELECT * FROM investigations WHERE {where_clause}"
                rows = self.db.execute(sql, params).fetchall()
                return [self._row_to_investigation(dict(row)) for row in rows]
            elif query:
                # Try FTS if available, fallback to LIKE
                rows = self.db["investigations"].rows_where(
                    "description LIKE ? OR subject_name LIKE ?",
                    [f"%{query}%", f"%{query}%"]
                )
                return [self._row_to_investigation(dict(row)) for row in rows]
            else:
                return self.list_investigations()
        except Exception as e:
            logger.error("Failed to search investigations", query=query, filters=filters, error=str(e))
            return []

    def get_investigation_stats(self) -> dict:
        """Get investigation statistics."""
        total_investigations = self.db["investigations"].count
        open_investigations = self.db["investigations"].count_where("status = ?", ["open"])
        critical_findings = self.db["findings"].count_where("severity = ?", ["critical"])

        return {
            "total_investigations": total_investigations,
            "open_investigations": open_investigations,
            "critical_findings": critical_findings
        }

    def create_finding(self, finding: FindingCreate) -> Finding:
        """Create a new finding."""
        from datetime import datetime
        from uuid import uuid4
        
        finding_dict = finding.dict()
        finding_dict["id"] = str(uuid4())
        finding_dict["investigation_id"] = str(finding_dict["investigation_id"])
        finding_dict["created_at"] = datetime.now().isoformat()
        finding_dict["updated_at"] = datetime.now().isoformat()
        finding_dict["evidence_references"] = json.dumps(finding_dict.get("evidence_references", []))

        self.db["findings"].insert(finding_dict)

        # Return as Finding object with parsed evidence_references
        finding_dict["evidence_references"] = json.loads(finding_dict["evidence_references"])
        return Finding(**finding_dict)

    def get_findings_by_investigation(self, investigation_id: str) -> list[Finding]:
        """Get all findings for an investigation."""
        try:
            id_str = str(investigation_id)
            query = "SELECT * FROM findings WHERE investigation_id = ? ORDER BY created_at DESC"
            rows = self.db.execute(query, [id_str]).fetchall()
            return [self._row_to_finding(dict(row)) for row in rows]
        except Exception as e:
            logger.error("Failed to get findings", investigation_id=investigation_id, error=str(e))
            return []

    def _row_to_investigation(self, row: dict) -> Investigation:
        """Convert database row to Investigation object."""
        row = dict(row)
        # NOTE: Don't fetch findings here to avoid infinite recursion
        # Let the model default handle empty findings list
        row["findings"] = []
        return Investigation(**row)

    def _row_to_finding(self, row: dict) -> Finding:
        """Convert database row to Finding object."""
        row = dict(row)
        row["created_at"] = row["created_at"]
        row["updated_at"] = row["updated_at"]
        row["evidence_references"] = json.loads(row.get("evidence_references", "[]"))
        return Finding(**row)

    # Generic item methods for API compatibility
    def list_items(self, limit: int = 100, offset: int = 0) -> list[Investigation]:
        """List items (alias for list_investigations for API compatibility)."""
        return self.list_investigations(limit=limit, offset=offset)

    def create_item(self, item_create) -> Investigation:
        """Create item (alias for create_investigation for API compatibility)."""
        # Convert ItemCreate to InvestigationCreate
        from datetime import datetime
        from uuid import uuid4

        from ..models.item import InvestigationCreate

        investigation_create = InvestigationCreate(
            case_number=f"CASE-{datetime.now().year}-{uuid4().hex[:6].upper()}",
            assigned_investigator="API User",
            subject_name=item_create.name,
            description=item_create.description
        )
        return self.create_investigation(investigation_create)

    def get_item(self, item_id: str) -> Investigation | None:
        """Get item (alias for get_investigation for API compatibility)."""
        return self.get_investigation(item_id)

    def update_item(self, item_id: str, updates: dict) -> bool:
        """Update item (alias for update_investigation for API compatibility)."""
        return self.update_investigation(item_id, updates)

    def delete_item(self, item_id: str) -> bool:
        """Delete item (alias for delete_investigation for API compatibility)."""
        return self.delete_investigation(item_id)