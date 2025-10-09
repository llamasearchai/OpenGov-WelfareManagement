"""Pytest configuration and shared fixtures."""

import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlite_utils import Database

from opengovwelfaremanagement.core.database import DatabaseManager
from opengovwelfaremanagement.services.agent_service import AgentService
from opengovwelfaremanagement.services.ollama_service import OllamaService
from opengovwelfaremanagement.storage.item_storage import InvestigationStorage
from opengovwelfaremanagement.web.app import app


@pytest.fixture
def temp_db_path() -> Generator[str, None, None]:
    """Create a temporary database file path."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    yield db_path
    if Path(db_path).exists():
        Path(db_path).unlink()


@pytest.fixture
def db_manager(temp_db_path: str) -> DatabaseManager:
    """Create a DatabaseManager with a temporary database."""
    return DatabaseManager(db_path=temp_db_path)


@pytest.fixture
def investigation_storage(temp_db_path: str) -> InvestigationStorage:
    """Create an InvestigationStorage with a temporary database."""
    db_manager = DatabaseManager(db_path=temp_db_path)
    db_manager.initialize()
    return InvestigationStorage(db_path=temp_db_path)


@pytest.fixture
def agent_service() -> AgentService:
    """Create an AgentService instance."""
    return AgentService()


@pytest.fixture
def ollama_service() -> OllamaService:
    """Create an OllamaService instance."""
    return OllamaService()


@pytest.fixture
def client(temp_db_path: str, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Create a FastAPI test client with a temporary database."""
    monkeypatch.setenv("OPENGOVWELFAREMANAGEMENT_DATABASE_URL", f"sqlite:///{temp_db_path}")

    db_manager = DatabaseManager(db_path=temp_db_path)
    db_manager.initialize()

    return TestClient(app)


@pytest.fixture
def authenticated_client(client: TestClient) -> TestClient:
    """Create an authenticated test client with valid token."""
    response = client.post(
        "/token",
        data={"username": "admin", "password": "admin123"}
    )
    token = response.json()["access_token"]
    client.headers = {"Authorization": f"Bearer {token}"}
    return client


@pytest.fixture(autouse=True)
def reset_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reset environment variables for each test."""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENGOVWELFAREMANAGEMENT_CONFIG", raising=False)


@pytest.fixture
def sample_investigation_data() -> dict:
    """Create sample investigation data for testing."""
    return {
        "case_number": "CASE-2024-000001",
        "status": "open",
        "priority": "high",
        "assigned_investigator": "Test Investigator",
        "subject_name": "Test Subject",
        "description": "This is a test investigation for unit testing purposes."
    }


@pytest.fixture
def sample_finding_data() -> dict:
    """Create sample finding data for testing."""
    return {
        "investigation_id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Test Finding",
        "content": "This is a test finding for unit testing purposes.",
        "severity": "medium",
        "category": "test",
        "evidence_references": ["TEST-001", "TEST-002"]
    }
