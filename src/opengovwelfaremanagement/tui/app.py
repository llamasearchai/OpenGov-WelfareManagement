"""Main TUI application using Textual for OpenGov-WelfareManagement."""

import asyncio

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.reactive import reactive
from textual.screen import Screen
from textual.widgets import (
    Button,
    DataTable,
    Footer,
    Header,
    Input,
    Label,
    Log,
    Markdown,
    Select,
)

from ..core.config import get_settings
from ..core.database import DatabaseManager
from ..services.agent_service import AgentService
from ..services.ollama_service import OllamaService
from ..storage.item_storage import InvestigationStorage


class WelcomeScreen(Screen):
    """Welcome screen with main menu."""

    BINDINGS = [
        Binding("1", "goto_investigations", "Investigations"),
        Binding("2", "goto_ai", "AI Analysis"),
        Binding("3", "goto_ollama", "Ollama Models"),
        Binding("4", "goto_database", "Database"),
        Binding("5", "goto_settings", "Settings"),
        Binding("q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header(show_clock=True)
        yield Container(
            Markdown(
                """
# OpenGov-WelfareManagement TUI

Welcome to the OpenGov-WelfareManagement Terminal User Interface.

## Available Operations

- **[1] Investigations** - View and manage investigations
- **[2] AI Analysis** - Run AI-powered analysis
- **[3] Ollama Models** - Manage Ollama models
- **[4] Database** - Database operations
- **[5] Settings** - System settings
- **[Q] Quit** - Exit application

Use number keys or arrow keys to navigate.
"""
            ),
            id="welcome-container",
        )
        yield Footer()

    def action_goto_investigations(self) -> None:
        """Navigate to investigations screen."""
        self.app.push_screen("investigations")

    def action_goto_ai(self) -> None:
        """Navigate to AI analysis screen."""
        self.app.push_screen("ai_analysis")

    def action_goto_ollama(self) -> None:
        """Navigate to Ollama screen."""
        self.app.push_screen("ollama")

    def action_goto_database(self) -> None:
        """Navigate to database screen."""
        self.app.push_screen("database")

    def action_goto_settings(self) -> None:
        """Navigate to settings screen."""
        self.app.push_screen("settings")

    def action_quit(self) -> None:
        """Quit the application."""
        self.app.exit()


class InvestigationsScreen(Screen):
    """Screen for viewing and managing investigations."""

    BINDINGS = [
        Binding("r", "refresh", "Refresh"),
        Binding("n", "new", "New Investigation"),
        Binding("escape", "back", "Back"),
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header(show_clock=True)
        yield Container(
            Label("Investigations", id="title"),
            DataTable(id="investigations-table"),
            id="investigations-container",
        )
        yield Footer()

    async def on_mount(self) -> None:
        """Load investigations on mount."""
        await self.load_investigations()

    async def load_investigations(self) -> None:
        """Load investigations from database."""
        table = self.query_one("#investigations-table", DataTable)
        table.clear(columns=True)
        table.add_columns("ID", "Case Number", "Status", "Priority", "Subject")

        storage = InvestigationStorage()
        investigations = storage.list_investigations(limit=50)

        for inv in investigations:
            table.add_row(
                str(inv.id)[:8],
                inv.case_number,
                inv.status,
                inv.priority,
                inv.subject_name,
            )

    def action_refresh(self) -> None:
        """Refresh investigations list."""
        asyncio.create_task(self.load_investigations())

    def action_new(self) -> None:
        """Create new investigation."""
        self.app.notify("New investigation form coming soon")

    def action_back(self) -> None:
        """Go back to main menu."""
        self.app.pop_screen()


class AIAnalysisScreen(Screen):
    """Screen for AI analysis operations."""

    BINDINGS = [
        Binding("escape", "back", "Back"),
    ]

    analysis_result: reactive[str] = reactive("")

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header(show_clock=True)
        yield Container(
            Label("AI Analysis", id="title"),
            Vertical(
                Label("Enter your analysis prompt:"),
                Input(placeholder="Analyze...", id="prompt-input"),
                Horizontal(
                    Select(
                        [("OpenAI", "openai"), ("Ollama", "ollama")],
                        prompt="Provider",
                        id="provider-select",
                    ),
                    Button("Run Analysis", variant="primary", id="run-button"),
                ),
                VerticalScroll(
                    Markdown(id="analysis-result"),
                ),
            ),
            id="ai-container",
        )
        yield Footer()

    @on(Button.Pressed, "#run-button")
    async def run_analysis(self) -> None:
        """Run AI analysis."""
        prompt_input = self.query_one("#prompt-input", Input)
        provider_select = self.query_one("#provider-select", Select)
        result_widget = self.query_one("#analysis-result", Markdown)

        prompt = prompt_input.value
        provider = str(provider_select.value) if provider_select.value else "ollama"

        if not prompt:
            self.app.notify("Please enter a prompt", severity="warning")
            return

        self.app.notify("Running analysis...")
        result_widget.update("Running analysis, please wait...")

        try:
            agent_service = AgentService()
            result = await agent_service.run_analysis(prompt, provider=provider)

            result_md = f"""
# Analysis Result

**Provider:** {provider}

## Response

{result.get('analysis', 'No analysis generated')}

**Confidence:** {result.get('confidence', 'N/A')}
"""
            result_widget.update(result_md)
            self.app.notify("Analysis complete", severity="information")
        except Exception as e:
            result_widget.update(f"Error: {str(e)}")
            self.app.notify(f"Analysis failed: {str(e)}", severity="error")

    def action_back(self) -> None:
        """Go back to main menu."""
        self.app.pop_screen()


class OllamaScreen(Screen):
    """Screen for Ollama model management."""

    BINDINGS = [
        Binding("r", "refresh", "Refresh"),
        Binding("escape", "back", "Back"),
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header(show_clock=True)
        yield Container(
            Label("Ollama Models", id="title"),
            DataTable(id="models-table"),
            Log(id="ollama-log"),
            id="ollama-container",
        )
        yield Footer()

    async def on_mount(self) -> None:
        """Load models on mount."""
        await self.load_models()

    async def load_models(self) -> None:
        """Load Ollama models."""
        table = self.query_one("#models-table", DataTable)
        log = self.query_one("#ollama-log", Log)

        table.clear(columns=True)
        table.add_columns("Name", "Size", "Modified")

        log.write_line("Checking Ollama connection...")

        try:
            ollama_service = OllamaService()
            is_connected = await ollama_service.check_connection()

            if not is_connected:
                log.write_line("Ollama is not running or not accessible")
                self.app.notify("Ollama not accessible", severity="warning")
                return

            log.write_line("Loading models...")
            models = await ollama_service.list_models()

            for model in models:
                table.add_row(
                    model.get("name", "Unknown"),
                    model.get("size", "Unknown"),
                    model.get("modified_at", "Unknown"),
                )

            log.write_line(f"Loaded {len(models)} models")
            self.app.notify(f"Loaded {len(models)} models", severity="information")
        except Exception as e:
            log.write_line(f"Error: {str(e)}")
            self.app.notify(f"Failed to load models: {str(e)}", severity="error")

    def action_refresh(self) -> None:
        """Refresh models list."""
        asyncio.create_task(self.load_models())

    def action_back(self) -> None:
        """Go back to main menu."""
        self.app.pop_screen()


class DatabaseScreen(Screen):
    """Screen for database operations."""

    BINDINGS = [
        Binding("i", "init_db", "Initialize"),
        Binding("s", "seed_db", "Seed Data"),
        Binding("escape", "back", "Back"),
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header(show_clock=True)
        yield Container(
            Label("Database Operations", id="title"),
            Vertical(
                Button("Initialize Database", id="init-button", variant="primary"),
                Button("Seed Sample Data", id="seed-button", variant="success"),
                Log(id="db-log"),
            ),
            id="db-container",
        )
        yield Footer()

    @on(Button.Pressed, "#init-button")
    async def init_database(self) -> None:
        """Initialize database."""
        log = self.query_one("#db-log", Log)
        log.write_line("Initializing database...")

        try:
            db_manager = DatabaseManager()
            db_manager.initialize()
            log.write_line("Database initialized successfully")
            self.app.notify("Database initialized", severity="information")
        except Exception as e:
            log.write_line(f"Error: {str(e)}")
            self.app.notify(f"Failed to initialize: {str(e)}", severity="error")

    @on(Button.Pressed, "#seed-button")
    async def seed_database(self) -> None:
        """Seed database with sample data."""
        log = self.query_one("#db-log", Log)
        log.write_line("Seeding database...")

        try:
            db_manager = DatabaseManager()
            db_manager.seed_sample_data()
            log.write_line("Database seeded successfully")
            self.app.notify("Database seeded", severity="information")
        except Exception as e:
            log.write_line(f"Error: {str(e)}")
            self.app.notify(f"Failed to seed: {str(e)}", severity="error")

    def action_init_db(self) -> None:
        """Initialize database action."""
        asyncio.create_task(self.init_database())

    def action_seed_db(self) -> None:
        """Seed database action."""
        asyncio.create_task(self.seed_database())

    def action_back(self) -> None:
        """Go back to main menu."""
        self.app.pop_screen()


class SettingsScreen(Screen):
    """Screen for system settings."""

    BINDINGS = [
        Binding("escape", "back", "Back"),
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header(show_clock=True)
        yield Container(
            Label("Settings", id="title"),
            VerticalScroll(
                Markdown(self.get_settings_markdown()),
            ),
            id="settings-container",
        )
        yield Footer()

    def get_settings_markdown(self) -> str:
        """Get settings as markdown."""
        settings = get_settings()
        return f"""
# System Settings

## Application
- **Name:** {settings.app_name}
- **Version:** {settings.version}
- **Debug:** {settings.debug}

## Database
- **URL:** {settings.database_url}

## AI Providers
- **OpenAI Model:** {settings.openai_model}
- **Ollama URL:** {settings.ollama_base_url}
- **Ollama Model:** {settings.ollama_model}

## Logging
- **Level:** {settings.log_level}
- **Structured:** {settings.structured_logging}

## Performance
- **Max Concurrent Analyses:** {settings.max_concurrent_analyses}
- **Request Timeout:** {settings.request_timeout}s
"""

    def action_back(self) -> None:
        """Go back to main menu."""
        self.app.pop_screen()


class OpenGovWelfareManagementApp(App):
    """OpenGov-WelfareManagement TUI Application."""

    CSS = """
    Screen {
        background: $surface;
    }

    #welcome-container {
        align: center middle;
        width: 80%;
        height: auto;
        padding: 2;
        border: thick $primary;
    }

    #title {
        width: 100%;
        text-align: center;
        text-style: bold;
        color: $accent;
        padding: 1;
    }

    DataTable {
        height: 70%;
        margin: 1;
    }

    Log {
        height: 30%;
        margin: 1;
        border: solid $primary;
    }

    Input {
        margin: 1;
    }

    Button {
        margin: 1;
    }

    Markdown {
        margin: 1;
        padding: 1;
    }
    """

    TITLE = "OpenGov-WelfareManagement"
    SUB_TITLE = "Welfare Fraud Investigation Platform"

    BINDINGS = [
        Binding("q", "quit", "Quit", show=True),
        Binding("d", "toggle_dark", "Toggle Dark Mode", show=False),
    ]

    SCREENS = {
        "welcome": WelcomeScreen,
        "investigations": InvestigationsScreen,
        "ai_analysis": AIAnalysisScreen,
        "ollama": OllamaScreen,
        "database": DatabaseScreen,
        "settings": SettingsScreen,
    }

    def on_mount(self) -> None:
        """Initialize the application."""
        self.push_screen("welcome")

    def action_toggle_dark(self) -> None:
        """Toggle dark mode."""
        self.dark = not self.dark


def main() -> None:
    """Run the TUI application."""
    app = OpenGovWelfareManagementApp()
    app.run()


if __name__ == "__main__":
    main()
