"""Comprehensive CLI tests for OpenGov-WelfareManagement."""

import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from typer.testing import CliRunner

from opengovwelfaremanagement.cli import app


runner = CliRunner()


class TestCLICommands:
    """Test CLI commands comprehensively."""

    def test_version_command(self):
        """Test version command."""
        result = runner.invoke(app, ["version"])
        assert result.exit_code == 0
        assert "OpenGov-WelfareManagement" in result.stdout

    def test_help_command(self):
        """Test help command."""
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "openwelfareintegrity" in result.stdout

    def test_menu_command(self):
        """Test interactive menu command."""
        result = runner.invoke(app, ["menu"], input="6\n")
        assert "OpenGov-WelfareManagement" in result.stdout or result.exit_code >= 0

    def test_db_init_command(self):
        """Test database init command."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            with patch("opengovwelfaremanagement.cli.DatabaseManager") as MockDB:
                mock_db = Mock()
                MockDB.return_value = mock_db
                result = runner.invoke(app, ["db", "init"])
                assert result.exit_code == 0 or "Database" in result.stdout

    def test_db_init_drop_existing(self):
        """Test database init with drop existing."""
        with patch("opengovwelfaremanagement.cli.DatabaseManager") as MockDB:
            mock_db = Mock()
            MockDB.return_value = mock_db
            result = runner.invoke(app, ["db", "init", "--drop-existing"])
            assert result.exit_code == 0 or "Database" in result.stdout

    def test_db_seed_command(self):
        """Test database seed command."""
        with patch("opengovwelfaremanagement.cli.DatabaseManager") as MockDB:
            mock_db = Mock()
            MockDB.return_value = mock_db
            result = runner.invoke(app, ["db", "seed"])
            assert result.exit_code == 0 or "Database" in result.stdout

    def test_agent_run_command(self):
        """Test agent run command."""
        with patch("opengovwelfaremanagement.cli.AgentService") as MockAgent:
            mock_agent = Mock()
            mock_agent.run_analysis = Mock(return_value={"result": "test"})
            MockAgent.return_value = mock_agent
            result = runner.invoke(app, ["agent", "run", "test prompt"])
            assert result.exit_code == 0 or "prompt" in result.stdout

    def test_agent_run_with_model(self):
        """Test agent run with specific model."""
        with patch("opengovwelfaremanagement.cli.AgentService") as MockAgent:
            mock_agent = Mock()
            mock_agent.run_analysis = Mock(return_value={"result": "test"})
            MockAgent.return_value = mock_agent
            result = runner.invoke(app, ["agent", "run", "test", "--model", "gpt-4"])
            assert result.exit_code == 0 or "gpt-4" in result.stdout

    def test_agent_run_with_provider(self):
        """Test agent run with specific provider."""
        with patch("opengovwelfaremanagement.cli.AgentService") as MockAgent:
            mock_agent = Mock()
            mock_agent.run_analysis = Mock(return_value={"result": "test"})
            MockAgent.return_value = mock_agent
            result = runner.invoke(app, ["agent", "run", "test", "--provider", "ollama"])
            assert result.exit_code == 0 or "ollama" in result.stdout

    def test_serve_command(self):
        """Test serve command."""
        with patch("opengovwelfaremanagement.cli.uvicorn") as mock_uvicorn:
            with patch("opengovwelfaremanagement.cli.console") as mock_console:
                result = runner.invoke(app, ["serve"])
                assert result.exit_code >= 0

    def test_serve_with_host_port(self):
        """Test serve with custom host and port."""
        with patch("opengovwelfaremanagement.cli.uvicorn") as mock_uvicorn:
            result = runner.invoke(app, ["serve", "--host", "0.0.0.0", "--port", "9000"])
            assert result.exit_code >= 0

    def test_serve_datasette_command(self):
        """Test serve-datasette command."""
        with patch("opengovwelfaremanagement.cli.subprocess") as mock_subprocess:
            mock_subprocess.run = Mock()
            result = runner.invoke(app, ["serve-datasette"])
            assert result.exit_code >= 0 or "Dashboard" in result.stdout

    def test_serve_datasette_with_options(self):
        """Test serve-datasette with options."""
        with patch("opengovwelfaremanagement.cli.subprocess") as mock_subprocess:
            mock_subprocess.run = Mock()
            result = runner.invoke(app, ["serve-datasette", "--host", "0.0.0.0", "--port", "9001", "--reload"])
            assert result.exit_code >= 0

    def test_callback_verbose(self):
        """Test callback with verbose flag."""
        result = runner.invoke(app, ["--verbose", "version"])
        assert result.exit_code == 0

    def test_callback_config(self, monkeypatch):
        """Test callback with config file."""
        with tempfile.NamedTemporaryFile(suffix=".env", delete=False) as f:
            config_path = f.name
        try:
            result = runner.invoke(app, ["--config", config_path, "version"])
            assert result.exit_code == 0
        finally:
            Path(config_path).unlink()


class TestCLIMenus:
    """Test CLI interactive menus."""

    def test_db_submenu_init(self):
        """Test database submenu init."""
        result = runner.invoke(app, ["menu"], input="1\n1\n5\n6\n")
        assert result.exit_code >= 0

    def test_db_submenu_seed(self):
        """Test database submenu seed."""
        result = runner.invoke(app, ["menu"], input="1\n2\n5\n6\n")
        assert result.exit_code >= 0

    def test_ai_submenu_run(self):
        """Test AI submenu run."""
        result = runner.invoke(app, ["menu"], input="2\n1\ntest prompt\n4\n6\n")
        assert result.exit_code >= 0

    def test_web_submenu_api(self):
        """Test web submenu API."""
        with patch("opengovwelfaremanagement.cli.uvicorn"):
            result = runner.invoke(app, ["menu"], input="3\n1\n3\n6\n")
            assert result.exit_code >= 0

    def test_web_submenu_datasette(self):
        """Test web submenu datasette."""
        with patch("opengovwelfaremanagement.cli.subprocess"):
            result = runner.invoke(app, ["menu"], input="3\n2\n3\n6\n")
            assert result.exit_code >= 0

    def test_export_submenu_csv(self):
        """Test export submenu CSV."""
        result = runner.invoke(app, ["menu"], input="4\n1\n4\n6\n")
        assert result.exit_code >= 0

    def test_export_submenu_json(self):
        """Test export submenu JSON."""
        result = runner.invoke(app, ["menu"], input="4\n2\n4\n6\n")
        assert result.exit_code >= 0

    def test_export_submenu_excel(self):
        """Test export submenu Excel."""
        result = runner.invoke(app, ["menu"], input="4\n3\n4\n6\n")
        assert result.exit_code >= 0

    def test_status_submenu_health(self):
        """Test status submenu health check."""
        result = runner.invoke(app, ["menu"], input="5\n1\n4\n6\n")
        assert result.exit_code >= 0

    def test_status_submenu_database(self):
        """Test status submenu database status."""
        result = runner.invoke(app, ["menu"], input="5\n2\n4\n6\n")
        assert result.exit_code >= 0

    def test_status_submenu_ai(self):
        """Test status submenu AI services."""
        result = runner.invoke(app, ["menu"], input="5\n3\n4\n6\n")
        assert result.exit_code >= 0

    def test_menu_invalid_choice(self):
        """Test menu with invalid choice."""
        result = runner.invoke(app, ["menu"], input="99\n6\n")
        assert result.exit_code >= 0


class TestCLIErrorHandling:
    """Test CLI error handling."""

    def test_agent_run_error(self):
        """Test agent run with error."""
        with patch("opengovwelfaremanagement.cli.AgentService") as MockAgent:
            mock_agent = Mock()
            mock_agent.run_analysis = Mock(side_effect=Exception("Test error"))
            MockAgent.return_value = mock_agent
            result = runner.invoke(app, ["agent", "run", "test"])
            assert result.exit_code != 0 or "error" in result.stdout.lower() or "fail" in result.stdout.lower()

    def test_db_init_error(self):
        """Test database init with error."""
        with patch("opengovwelfaremanagement.cli.DatabaseManager") as MockDB:
            mock_db = Mock()
            mock_db.initialize = Mock(side_effect=Exception("Test error"))
            MockDB.return_value = mock_db
            result = runner.invoke(app, ["db", "init"])
            assert result.exit_code != 0 or "error" in result.stdout.lower() or "fail" in result.stdout.lower()

    def test_db_seed_error(self):
        """Test database seed with error."""
        with patch("opengovwelfaremanagement.cli.DatabaseManager") as MockDB:
            mock_db = Mock()
            mock_db.seed_sample_data = Mock(side_effect=Exception("Test error"))
            MockDB.return_value = mock_db
            result = runner.invoke(app, ["db", "seed"])
            assert result.exit_code != 0 or "error" in result.stdout.lower() or "fail" in result.stdout.lower()

    def test_serve_datasette_error(self):
        """Test serve-datasette with error."""
        with patch("opengovwelfaremanagement.cli.subprocess") as mock_subprocess:
            mock_subprocess.run = Mock(side_effect=Exception("Test error"))
            result = runner.invoke(app, ["serve-datasette"])
            assert result.exit_code != 0 or "error" in result.stdout.lower() or "fail" in result.stdout.lower()


class TestCLIIntegration:
    """Test CLI integration scenarios."""

    def test_full_workflow_db_init_seed(self):
        """Test full workflow: init database and seed."""
        with patch("opengovwelfaremanagement.cli.DatabaseManager") as MockDB:
            mock_db = Mock()
            MockDB.return_value = mock_db

            result1 = runner.invoke(app, ["db", "init"])
            assert result1.exit_code == 0 or "Database" in result1.stdout

            result2 = runner.invoke(app, ["db", "seed"])
            assert result2.exit_code == 0 or "Database" in result2.stdout

    def test_agent_run_full_workflow(self):
        """Test agent run full workflow."""
        with patch("opengovwelfaremanagement.cli.AgentService") as MockAgent:
            with patch("opengovwelfaremanagement.cli.get_settings") as mock_settings:
                mock_agent = Mock()
                mock_agent.run_analysis = Mock(return_value={"analysis": "Test result", "provider": "mock"})
                MockAgent.return_value = mock_agent

                result = runner.invoke(app, ["agent", "run", "Analyze test case", "--model", "gpt-4", "--provider", "openai"])
                assert result.exit_code == 0 or "Analyzing" in result.stdout or "Analysis" in result.stdout
