.PHONY: help install install-dev test lint format type-check security clean run tui serve datasette docker-build docker-run docs

# Colors for terminal output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)OpenGov-WelfareManagement - Available Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

# Installation targets
install: ## Install package with uv
	uv sync

install-dev: ## Install package with dev dependencies
	uv sync --extra dev

install-venv: ## Install in virtualenv (traditional method)
	python -m venv .venv && source .venv/bin/activate && pip install -e .

# Testing targets
test: ## Run tests with pytest
	uv run pytest -q

test-verbose: ## Run tests with verbose output
	uv run pytest -v

test-cov: ## Run tests with coverage
	uv run pytest --cov=opengovwelfaremanagement --cov-report=term-missing --cov-report=html --cov-report=xml

test-tox: ## Run tests in all tox environments
	tox -q -p auto

test-benchmark: ## Run performance benchmarks
	uv run pytest -v tests/ -m benchmark --benchmark-only

test-property: ## Run property-based tests
	uv run pytest -v tests/ -m property

# Code quality targets
lint: ## Run linting checks
	uv run ruff check src/ tests/
	uv run black --check src/ tests/
	uv run isort --check-only src/ tests/

format: ## Format code
	uv run black src/ tests/
	uv run isort src/ tests/
	uv run ruff check --fix src/ tests/

type-check: ## Run type checking
	uv run mypy src/

type-check-pyright: ## Run Pyright type checking
	uv run pyright src/

security: ## Run security checks
	uv run bandit -r src/ -c pyproject.toml
	uv run safety check --json

secrets-scan: ## Scan for secrets
	uv run detect-secrets scan --baseline .secrets.baseline

pre-commit: ## Run pre-commit hooks
	uv run pre-commit run --all-files

# Application targets
run: ## Run the FastAPI application
	uv run opengov-welfaremanagement serve --host 127.0.0.1 --port 8000

tui: ## Launch Terminal UI
	uv run opengov-welfaremanagement-tui

serve: ## Alias for run
	make run

datasette: ## Run Datasette dashboard
	uv run opengov-welfaremanagement serve-datasette --host 127.0.0.1 --port 8001

# Database targets
db-init: ## Initialize database
	uv run opengov-welfaremanagement db init

db-seed: ## Seed database with sample data
	uv run opengov-welfaremanagement db seed

db-reset: ## Reset database (drop and reinitialize)
	uv run opengov-welfaremanagement db init --drop-existing
	uv run opengov-welfaremanagement db seed

# Docker targets
docker-build: ## Build Docker image
	docker build --target runtime -t opengovwelfaremanagement:latest .

docker-build-dev: ## Build Docker image for development
	docker build --target builder -t opengovwelfaremanagement:dev .

docker-run: ## Run Docker container
	docker run --rm -p 8000:8000 -p 8001:8001 opengovwelfaremanagement:latest

docker-compose-up: ## Start all services with docker-compose
	docker compose up -d

docker-compose-down: ## Stop all services
	docker compose down

docker-compose-logs: ## View logs
	docker compose logs -f

# Documentation targets
docs: ## Build documentation
	cd docs && uv run mkdocs build --clean

docs-serve: ## Serve documentation locally
	cd docs && uv run mkdocs serve

# Ollama targets
ollama-models: ## List Ollama models
	llm models

ollama-pull: ## Pull a specific Ollama model (usage: make ollama-pull MODEL=llama3)
	llm install llm-ollama
	llm -m ollama:$(or $(MODEL),llama3)

# LLM targets
llm-query: ## Run LLM query (usage: make llm-query PROMPT="your prompt")
	llm -m ollama:llama3 "$(PROMPT)"

# Cleanup targets
clean: ## Clean build artifacts and caches
	rm -rf build/ dist/ *.egg-info/ .eggs/
	rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/ .tox/ .coverage htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	find . -type f -name '*.pyo' -delete
	find . -type f -name '*.egg' -delete

clean-data: ## Clean data directory (WARNING: deletes database)
	@echo "$(RED)WARNING: This will delete the database!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		rm -rf data/*.db data/*.sqlite data/*.sqlite3; \
		echo "$(GREEN)Data cleaned$(NC)"; \
	fi

# Development workflow
dev-setup: install-dev db-init db-seed ## Complete development setup
	@echo "$(GREEN)Development environment ready!$(NC)"
	@echo "Run 'make run' to start the server or 'make tui' for the Terminal UI"

dev-reset: clean-data clean dev-setup ## Reset development environment

# CI/CD targets
ci-test: lint type-check test-cov ## Run all CI checks

ci-full: ci-test security ## Run all CI checks including security

# Release targets
build: ## Build distribution packages
	uv run hatch build

publish-test: build ## Publish to TestPyPI
	uv run hatch publish -r test

publish: build ## Publish to PyPI
	uv run hatch publish

# Hatch environment targets
hatch-test: ## Run tests in hatch environment
	hatch run test:pytest

hatch-lint: ## Run linting in hatch environment
	hatch run lint:check

hatch-docs: ## Build docs in hatch environment
	hatch run docs:build

# Lock file generation
lock: ## Generate uv.lock file
	uv lock

lock-update: ## Update uv.lock file
	uv lock --upgrade

# SBOM generation
sbom: ## Generate Software Bill of Materials
	uv export --format requirements.txt > sbom-requirements.txt
	@echo "$(GREEN)SBOM generated: sbom-requirements.txt$(NC)"

# Vulnerability scanning
scan: ## Run vulnerability scan with Trivy
	docker run --rm -v $$(pwd):/scan aquasec/trivy fs --security-checks vuln,config /scan

# All-in-one targets
all: clean install-dev lint type-check test ## Run all checks

verify: ci-full ## Verify codebase is production-ready
	@echo "$(GREEN)All checks passed!$(NC)"
