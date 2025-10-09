"""Tests for OpenGov-WelfareManagement core functionality."""

import pytest
from unittest.mock import patch, MagicMock
import tempfile
import os

from opengovwelfaremanagement.core.config import Settings, get_settings
from opengovwelfaremanagement.core.database import DatabaseManager


class TestSettings:
    """Test settings configuration."""

    def test_default_settings(self):
        """Test default settings values."""
        settings = Settings()
        assert settings.app_name == "OpenGov-WelfareManagement"
        assert settings.version == "1.0.0"
        assert settings.debug is False
        assert settings.database_url == "sqlite:///data/opengovwelfaremanagement.db"
        assert settings.openai_model == "gpt-4"
        assert settings.ollama_model == "llama2:7b"

    def test_environment_variable_override(self):
        """Test environment variable overrides."""
        with patch.dict(os.environ, {
            "DEBUG": "true",
            "DATABASE_URL": "sqlite:///test.db",
            "OPENAI_API_KEY": "test-key"
        }, clear=False):
            # Need to create fresh settings object that reads env vars
            from opengovwelfaremanagement.core.config import Settings
            settings = Settings()
            assert settings.debug is True
            assert settings.database_url == "sqlite:///test.db"
            assert settings.openai_api_key == "test-key"

    def test_get_settings_function(self):
        """Test get_settings function."""
        settings = get_settings()
        assert isinstance(settings, Settings)
        assert settings.app_name == "OpenGov-WelfareManagement"


class TestDatabaseManager:
    """Test database manager functionality."""

    def test_database_manager_initialization(self):
        """Test database manager initialization."""
        with patch.dict(os.environ, {"DATABASE_URL": "sqlite:///test.db"}, clear=False):
            from opengovwelfaremanagement.core.config import Settings
            settings = Settings()
            db_manager = DatabaseManager()
            assert db_manager.db_path == "test.db"

    def test_database_manager_custom_path(self):
        """Test database manager with custom path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            custom_path = os.path.join(tmpdir, "path.db")
            db_manager = DatabaseManager(custom_path)
            assert db_manager.db_path == custom_path

    def test_database_initialization(self):
        """Test database initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            db_manager = DatabaseManager(db_path)
            db_manager.initialize()
            
            # Verify database file was created
            assert os.path.exists(db_path)
            
            # Verify tables were created
            assert "investigations" in db_manager.db.table_names()
            assert "findings" in db_manager.db.table_names()

    def test_database_seed_sample_data(self):
        """Test database seeding with sample data."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            db_manager = DatabaseManager(db_path)
            db_manager.initialize()
            db_manager.seed_sample_data()
            
            # Verify sample data was inserted
            investigations = list(db_manager.db["investigations"].rows)
            findings = list(db_manager.db["findings"].rows)
            
            assert len(investigations) >= 2
            assert len(findings) >= 2

    def test_database_migration(self):
        """Test database migration functionality."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            db_manager = DatabaseManager(db_path)
            db_manager.initialize()
            
            # Run migrations
            db_manager.migrate()
            
            # Verify migrations completed without errors
            assert "investigations" in db_manager.db.table_names()
            assert "findings" in db_manager.db.table_names()

