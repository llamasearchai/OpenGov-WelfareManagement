# OpenGov-WelfareManagement

<p align="center">
  <img src="OpenGov-WelfareIntegrity.png" alt="OpenGov Welfare Integrity Logo" width="800" />
</p>

**Comprehensive welfare fraud investigation and program integrity system for county social services departments conducting investigations under California POST standards**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org/downloads/)
[![CI](https://github.com/llamasearchai/OpenGov-WelfareManagement/actions/workflows/ci.yml/badge.svg)](https://github.com/llamasearchai/OpenGov-WelfareManagement/actions/workflows/ci.yml)

OpenGov-WelfareManagement is a production-grade Python system The system integrates AI/ML capabilities with regulatory compliance workflows to support government agencies and organizations.

## Key Features

- **AI-Powered Analysis**: Integrated OpenAI and Ollama support for intelligent analysis
- **Regulatory Compliance**: Built-in compliance checking and reporting
- **Multi-Provider LLM Support**: Graceful fallback between OpenAI, Ollama, and local models
- **Terminal User Interface**: Interactive TUI built with Textual for keyboard-driven workflows
- **Production-Ready**: Complete with testing, documentation, and deployment tools
- **Security Hardened**: JWT authentication, rate limiting, input validation, and security headers
- **Observable**: Structured logging, metrics, and health checks

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
  - [Command Line Interface](#command-line-interface)
  - [Terminal User Interface](#terminal-user-interface)
  - [Web API](#web-api)
  - [Datasette Dashboard](#datasette-dashboard)
- [Configuration](#configuration)
- [Development](#development)
  - [Environment Setup](#environment-setup)
  - [Testing](#testing)
  - [Code Quality](#code-quality)
- [Docker](#docker)
- [CI/CD](#cicd)
- [Contributing](#contributing)
- [License](#license)

## Installation

### Prerequisites

- Python 3.11 or higher
- uv (recommended) or pip
- SQLite 3.8 or higher
- Optional: Ollama for local LLM support
- Optional: Docker for containerized deployment

### Install with uv (Recommended)

```bash
# Clone the repository
git clone https://github.com/llamasearchai/OpenGov-WelfareManagement.git
cd OpenGov-WelfareManagement

# Create virtual environment and install dependencies
uv sync

# For development dependencies
uv sync --extra dev

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Install with Traditional virtualenv

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install package
pip install -e .

# For development
pip install -e .[dev]
```

### Install with Tox

```bash
# Run in isolated environment
tox -e py311

# Run all environments
tox -p auto
```

### Install with Hatch

```bash
# Run tests
hatch run test:pytest

# Build package
hatch build
```

## Quick Start

### 1. Initialize the Database

```bash
uv run opengov-welfaremanagement db init
uv run opengov-welfaremanagement db seed
```

Alternatively using make/just:

```bash
make db-init db-seed
# or
just db-init db-seed
```

### 2. Start the Terminal UI

```bash
uv run opengov-welfaremanagement-tui
# or
make tui
# or
just tui
```

### 3. Start the Web API

```bash
uv run opengov-welfaremanagement serve
# or
make run
# or
just run
```

Access the API at http://127.0.0.1:8000 and documentation at http://127.0.0.1:8000/docs

### 4. Start the Datasette Dashboard

```bash
uv run opengov-welfaremanagement serve-datasette
# or
make datasette
# or
just datasette
```

Access Datasette at http://127.0.0.1:8001

## Usage

### Command Line Interface

The CLI provides comprehensive commands for all operations:

```bash
# Show help
uv run opengov-welfaremanagement --help

# Database operations
uv run opengov-welfaremanagement db init
uv run opengov-welfaremanagement db seed
uv run opengov-welfaremanagement db init --drop-existing

# AI Analysis
uv run opengov-welfaremanagement agent run "Analyze this investigation"

# Version info
uv run opengov-welfaremanagement version

# Interactive menu
uv run opengov-welfaremanagement menu
```

### Terminal User Interface

Launch the interactive TUI for keyboard-driven operations:

```bash
uv run opengov-welfaremanagement-tui
```

**TUI Features:**
- **Investigations**: View and manage investigations with table navigation
- **AI Analysis**: Run AI-powered analysis with provider selection
- **Ollama Models**: Manage and view Ollama models
- **Database**: Initialize and seed database operations
- **Settings**: View and manage system settings

**Keyboard Shortcuts:**
- `1-5`: Navigate to different screens
- `q`: Quit application
- `r`: Refresh current view
- `escape`: Go back to main menu
- `d`: Toggle dark mode

### Web API

Start the FastAPI server:

```bash
uv run opengov-welfaremanagement serve --host 127.0.0.1 --port 8000
```

**Authentication:**

```bash
# Get access token
curl -X POST "http://127.0.0.1:8000/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# Use token in requests
curl -H "Authorization: Bearer <token>" \
  http://127.0.0.1:8000/api/items
```

**Endpoints:**
- `GET /` - API information
- `GET /health` - Health check
- `POST /token` - Get JWT token
- `GET /api/items` - List items
- `POST /api/items` - Create item (requires auth)
- `GET /api/items/{id}` - Get item
- `PUT /api/items/{id}` - Update item
- `DELETE /api/items/{id}` - Delete item
- `POST /api/analysis` - Run AI analysis (requires auth)
- `GET /api/stats` - Get statistics

Full API documentation: http://127.0.0.1:8000/docs

### Datasette Dashboard

Browse and query data with Datasette:

```bash
uv run opengov-welfaremanagement serve-datasette --port 8001
```

Or using direct Datasette command:

```bash
datasette serve data/opengovwelfaremanagement.db -p 8001
```

### Ollama Integration

**List available models:**

```bash
llm models
```

**Pull a model:**

```bash
make ollama-pull MODEL=llama3
# or
just ollama-pull llama3
```

**Query with LLM:**

```bash
llm -m ollama:llama3 "Analyze this investigation data"
# or
make llm-query PROMPT="your prompt here"
# or
just llm-query "your prompt here"
```

**Using llm-cmd for terminal commands:**

```bash
llm install llm-cmd
llm cmd "list files in current directory"
```

### sqlite-utils Workflows

**Query database:**

```bash
sqlite-utils query data/opengovwelfaremanagement.db \
  "SELECT * FROM investigations WHERE status='open'"
```

**List tables:**

```bash
sqlite-utils tables data/opengovwelfaremanagement.db
```

**Insert data:**

```bash
echo '[{"name": "test", "status": "open"}]' | \
  sqlite-utils insert data/opengovwelfaremanagement.db investigations -
```

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

**Required Variables:**
- `OPENAI_API_KEY` - OpenAI API key (get from https://platform.openai.com/api-keys)

**Optional Variables:**
- `OPENGOVWELFAREMANAGEMENT_DATABASE_URL` - Database connection string
- `OPENGOVWELFAREMANAGEMENT_OLLAMA_BASE_URL` - Ollama server URL
- `OPENGOVWELFAREMANAGEMENT_LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `OPENGOVWELFAREMANAGEMENT_SECRET_KEY` - JWT secret key for authentication

**Security Note:** Never commit `.env` files. Use environment variables in production.

### Configuration File

Settings are managed via Pydantic Settings in `src/opengovwelfaremanagement/core/config.py`.

## Development

### Environment Setup

**Using uv (recommended):**

```bash
# Install with dev dependencies
uv sync --extra dev

# Activate environment
source .venv/bin/activate
```

**Using virtualenv:**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

**Using Makefile:**

```bash
make dev-setup
```

**Using justfile:**

```bash
just dev-setup
```

### Testing

**Run tests:**

```bash
# Using uv
uv run pytest -q

# With coverage
uv run pytest --cov=opengovwelfaremanagement --cov-report=term-missing --cov-report=html --cov-report=xml --cov-fail-under=85

# Using make
make test
make test-cov

# Using just
just test
just test-cov

# Using tox (multiple Python versions)
tox -p auto
```

**Test types:**
- Unit tests: `pytest -m unit`
- Integration tests: `pytest -m integration`
- Slow tests excluded: `pytest -m "not slow"`
- Benchmarks: `pytest --benchmark-only`

**Coverage threshold:** 85% (enforced in CI)

### Code Quality

**Linting:**

```bash
# Check code
uv run ruff check src/ tests/

# Auto-fix
uv run ruff check --fix src/ tests/

# Using make/just
make lint
just lint
```

**Formatting:**

```bash
# Check formatting
uv run black --check src/ tests/
uv run isort --check-only src/ tests/

# Format code
uv run black src/ tests/
uv run isort src/ tests/

# Using make/just
make format
just format
```

**Type Checking:**

```bash
# MyPy
uv run mypy src/

# Pyright
uv run pyright src/

# Using make/just
make type-check
just type-check
```

**Security Scanning:**

```bash
# Bandit
uv run bandit -r src/ -c pyproject.toml

# Safety
uv run safety check --json

# Detect secrets
uv run detect-secrets scan --baseline .secrets.baseline

# Using make/just
make security
just security
```

**Pre-commit Hooks:**

```bash
# Install hooks
uv run pre-commit install

# Run manually
uv run pre-commit run --all-files

# Using make/just
make pre-commit
just pre-commit
```

### All Quality Checks

```bash
# Run all checks
make ci-full
# or
just ci-full

# Verify production readiness
make verify
# or
just verify
```

## Docker

### Build Image

**Production build:**

```bash
docker build --target runtime -t opengovwelfaremanagement:latest .
# or
make docker-build
# or
just docker-build
```

**Development build:**

```bash
docker build --target builder -t opengovwelfaremanagement:dev .
# or
make docker-build-dev
# or
just docker-build-dev
```

### Run Container

```bash
docker run --rm -p 8000:8000 -p 8001:8001 \
  -e OPENAI_API_KEY=your-key \
  opengovwelfaremanagement:latest
# or
make docker-run
# or
just docker-run
```

### Docker Compose

**Start all services:**

```bash
docker compose up -d
# or
make docker-compose-up
# or
just docker-compose-up
```

Services:
- `app`: Main FastAPI application (port 8000)
- `datasette`: Datasette dashboard (port 8001)
- `ollama`: Ollama LLM service (port 11434)

**View logs:**

```bash
docker compose logs -f
# or
make docker-compose-logs
# or
just docker-compose-logs
```

**Stop services:**

```bash
docker compose down
# or
make docker-compose-down
# or
just docker-compose-down
```

### SBOM and Vulnerability Scanning

**Generate SBOM:**

```bash
uv export --format requirements.txt > sbom-requirements.txt
# or
make sbom
# or
just sbom
```

**Vulnerability scan:**

```bash
docker run --rm -v $(pwd):/scan \
  aquasec/trivy fs --security-checks vuln,config /scan
# or
make scan
# or
just scan
```

## CI/CD

GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push and pull request:

**Jobs:**
- Lint with Ruff
- Type check with MyPy
- Test with pytest (Python 3.11, 3.12)
- Security scan with Bandit
- Coverage upload
- Docker build
- Documentation build

**Matrix strategy:**
- Python versions: 3.11, 3.12
- Operating systems: ubuntu-latest, macos-latest

**Quality gates:**
- All tests must pass
- Coverage must be >= 85%
- No linting errors
- No type errors
- No security vulnerabilities

### Publishing to PyPI

**TestPyPI:**

```bash
make publish-test
# or
just publish-test
# or
hatch publish -r test
```

**PyPI:**

```bash
make publish
# or
just publish
# or
hatch publish
```

## Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Workflow

1. Fork and clone the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Install dev dependencies: `uv sync --extra dev`
4. Make your changes
5. Run tests: `uv run pytest`
6. Run quality checks: `make ci-full` or `just ci-full`
7. Format code: `make format` or `just format`
8. Commit changes: `git commit -m "Add: your feature"`
9. Push and create a pull request

### Code Style

- Python 3.11+ with type hints (mypy strict)
- Line length: 88 (Black)
- Import sorting: isort (profile=black)
- Linting: Ruff (E, F, I, N, B, C4, UP, SIM)
- Naming: snake_case for modules/functions, PascalCase for classes

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Issues**: [GitHub Issues](https://github.com/llamasearchai/OpenGov-WelfareManagement/issues)
- **Discussions**: [GitHub Discussions](https://github.com/llamasearchai/OpenGov-WelfareManagement/discussions)

## Architecture

### Module Structure

```
src/opengovwelfaremanagement/
├── __init__.py
├── cli.py                 # Typer CLI application
├── core/                  # Core settings and database
│   ├── config.py
│   └── database.py
├── models/                # Pydantic models
│   └── item.py
├── services/              # Business logic services
│   ├── agent_service.py   # AI agent operations
│   └── ollama_service.py  # Ollama integration
├── storage/               # Data access layer
│   └── item_storage.py
├── tui/                   # Terminal UI
│   └── app.py
├── utils/                 # Utilities
│   └── logging.py
└── web/                   # FastAPI application
    └── app.py
```

### Technology Stack

- **CLI**: Typer, Rich, Questionary
- **TUI**: Textual
- **Web**: FastAPI, Uvicorn
- **Database**: SQLite, sqlite-utils, Datasette
- **AI/LLM**: OpenAI SDK, Ollama, llm toolkit
- **Testing**: pytest, pytest-cov, pytest-asyncio
- **Quality**: Ruff, Black, isort, MyPy, Pyright
- **Security**: Bandit, Safety, python-jose, passlib
- **Observability**: structlog, prometheus-client, OpenTelemetry
- **Build**: uv, hatch, tox
- **Containers**: Docker, docker-compose

## Troubleshooting

### Common Issues

**Issue: Import errors for jose or passlib**
```bash
# Solution: Install with dependencies
uv sync
# or
pip install -e .[web]
```

**Issue: Database not found**
```bash
# Solution: Initialize database
uv run opengov-welfaremanagement db init
```

**Issue: Ollama not accessible**
```bash
# Solution: Ensure Ollama is running
# macOS/Linux:
ollama serve

# Or use Docker:
docker run -d -p 11434:11434 ollama/ollama:latest
```

**Issue: Authentication fails**
```bash
# Solution: Use correct default credentials
# Username: admin
# Password: admin123
# Change these in production!
```

## FAQ

**Q: How do I change the database location?**

A: Set `OPENGOVWELFAREMANAGEMENT_DATABASE_URL` environment variable.

**Q: Can I use a different AI provider?**

A: Yes, the system supports OpenAI and Ollama with graceful fallback.

**Q: How do I add custom analysis prompts?**

A: Modify `src/opengovwelfaremanagement/services/agent_service.py`.

**Q: Is there a rate limit on the API?**

A: Yes, default is 60 requests per minute per IP. Configurable via middleware.

**Q: How do I deploy to production?**

A: Use Docker with proper environment variables. See Docker section.

---

**Author: Nik Jois**

**Built with Python, FastAPI, Textual, OpenAI, Ollama, Datasette, and sqlite-utils**
