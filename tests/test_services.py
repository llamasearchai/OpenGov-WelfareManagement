"""Tests for services."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from opengovwelfaremanagement.services.agent_service import AgentService
from opengovwelfaremanagement.services.ollama_service import OllamaService


class TestAgentService:
    """Test AI agent service."""

    @pytest.mark.asyncio
    async def test_agent_service_initialization(self):
        """Test agent service initialization."""
        service = AgentService()
        assert service is not None

    @pytest.mark.asyncio
    async def test_run_analysis_mock(self):
        """Test running analysis with mock provider."""
        service = AgentService()
        result = await service.run_analysis(
            "Test prompt",
            provider="mock"
        )
        assert "analysis" in result
        assert "confidence" in result
        assert result["confidence"] == "mock"

    @pytest.mark.asyncio
    async def test_generate_investigation_summary(self):
        """Test generating investigation summary."""
        service = AgentService()
        # This will use mock provider
        summary = await service.generate_investigation_summary(
            case_number="CASE-001",
            findings=["Finding 1", "Finding 2"],
        )
        assert summary is not None
        assert isinstance(summary, str)


class TestOllamaService:
    """Test Ollama service."""

    @pytest.mark.asyncio
    async def test_ollama_service_initialization(self):
        """Test Ollama service initialization."""
        service = OllamaService()
        assert service is not None
        assert service.base_url == "http://localhost:11434"

    @pytest.mark.asyncio
    async def test_check_connection_failure(self):
        """Test connection check when Ollama is not available."""
        service = OllamaService()
        # Mock the HTTP call to fail
        with patch("httpx.AsyncClient.get", side_effect=Exception("Connection failed")):
            is_connected = await service.check_connection()
            assert is_connected is False

    @pytest.mark.asyncio
    async def test_list_models_empty(self):
        """Test listing models when none available."""
        service = OllamaService()
        # Mock the HTTP call
        mock_response = MagicMock()
        mock_response.json.return_value = {"models": []}
        
        with patch("httpx.AsyncClient.get", return_value=mock_response):
            models = await service.list_models()
            assert models == []

    @pytest.mark.asyncio
    async def test_generate_with_fallback(self):
        """Test generation with fallback on error."""
        service = OllamaService()
        # Mock failed generation
        with patch("httpx.AsyncClient.post", side_effect=Exception("Generation failed")):
            result = await service.generate(
                prompt="Test prompt",
                model="llama2:7b"
            )
            # Should return error indication
            assert result is not None
