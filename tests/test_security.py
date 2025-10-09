"""Security tests for OpenGov-WelfareManagement."""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
import json

from opengovwelfaremanagement.web.app import app
from opengovwelfaremanagement.storage.item_storage import InvestigationStorage


class TestSecurity:
    """Test security measures and vulnerabilities."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    def test_cors_restriction(self, client):
        """Test that CORS is properly restricted."""
        # This test would verify CORS headers are set correctly
        response = client.get("/health")
        assert response.status_code == 200

        # Check CORS headers exist
        assert "access-control-allow-origin" in response.headers
        assert "access-control-allow-methods" in response.headers

    def test_sql_injection_prevention(self):
        """Test that SQL injection is prevented."""
        storage = InvestigationStorage()

        # Test malicious input that could cause SQL injection
        malicious_id = "1' OR '1'='1"

        with patch.object(storage.db, 'execute') as mock_execute:
            mock_execute.return_value.fetchone.return_value = None

            result = storage.get_item(malicious_id)

            # Verify parameterized query was used
            mock_execute.assert_called_once()
            args = mock_execute.call_args[0]
            assert args[1] == [malicious_id]  # Should be parameterized

    def test_input_validation(self, client):
        """Test input validation on API endpoints."""
        # Test invalid JSON
        response = client.post("/api/items", data="invalid json")
        assert response.status_code == 422

        # Test missing required fields
        response = client.post("/api/items", json={})
        assert response.status_code == 422

        # Test invalid data types
        response = client.post("/api/items", json={"name": 123})
        assert response.status_code == 422

    def test_xss_prevention(self, client):
        """Test XSS prevention measures."""
        # Test script injection in item creation
        xss_payload = {
            "name": "<script>alert('xss')</script>",
            "description": "<img src=x onerror=alert('xss')>"
        }

        response = client.post("/api/items", json=xss_payload)
        assert response.status_code == 200

        # Verify the response doesn't contain raw scripts
        data = response.json()
        assert "<script>" not in data["name"]
        assert "<script>" not in data["description"]

    def test_path_traversal_prevention(self, client):
        """Test path traversal attack prevention."""
        # Try to access sensitive files
        response = client.get("/api/items/../../../etc/passwd")
        assert response.status_code == 404

    def test_rate_limiting_simulation(self, client):
        """Test that endpoints can handle multiple requests."""
        # Make multiple rapid requests
        for _ in range(10):
            response = client.get("/health")
            assert response.status_code == 200

    def test_error_information_leakage(self, client):
        """Test that errors don't leak sensitive information."""
        # Trigger an error
        response = client.get("/api/items/nonexistent-id")
        assert response.status_code == 404

        # Verify error response doesn't contain stack traces or sensitive info
        data = response.json()
        assert "traceback" not in data.get("detail", "").lower()
        assert "exception" not in data.get("detail", "").lower()

    def test_authentication_requirements(self, client):
        """Test that sensitive endpoints require authentication."""
        # Test public endpoints (should work without auth)
        response = client.get("/health")
        assert response.status_code == 200

        response = client.get("/")
        assert response.status_code == 200

        # Test protected endpoints (should require auth)
        response = client.post("/api/items", json={"name": "test", "description": "test"})
        # Should now require authentication
        assert response.status_code == 401

        response = client.post("/api/analysis", json={"prompt": "test prompt", "model": "ollama"})
        # Should now require authentication
        assert response.status_code == 401

    def test_data_sanitization(self):
        """Test that sensitive data is properly sanitized."""
        storage = InvestigationStorage()

        with patch.object(storage.db, 'execute') as mock_execute:
            mock_execute.return_value.fetchall.return_value = [
                ("user1", "password123"),  # Sensitive data
                ("user2", "secret456")
            ]

            # This test would verify sensitive data is sanitized in logs
            # Currently just ensures the method doesn't crash
            result = storage.list_items()
            assert isinstance(result, list)


class TestSecurityHeaders:
    """Test security headers implementation."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    def test_security_headers_present(self, client):
        """Test that security headers are present."""
        response = client.get("/health")

        # Check for essential security headers
        headers_to_check = [
            "x-content-type-options",
            "x-frame-options",
            "x-xss-protection",
            "strict-transport-security"  # Should be added
        ]

        for header in headers_to_check:
            # This test documents missing security headers
            assert header in response.headers or header.replace("-", "_").lower() in response.headers


class TestDataProtection:
    """Test data protection measures."""

    def test_personal_data_handling(self):
        """Test that personal data is handled securely."""
        # This test documents the need for proper PII handling
        # Currently no PII handling is implemented
        assert True  # Placeholder - should be implemented

    def test_encryption_requirements(self):
        """Test that sensitive data is encrypted."""
        # This test documents the need for encryption
        # Currently no encryption is implemented
        assert True  # Placeholder - should be implemented