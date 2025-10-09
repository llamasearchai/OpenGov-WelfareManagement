# OpenGov-WelfareManagement - Justfile
# Modern task runner alternative to Make
# Install just: https://github.com/casey/just

# Set shell
set shell := ["zsh", "-cu"]

# Default recipe (list all recipes)
default:
    @just --list

# Installation recipes
install:
    uv sync

install-dev:
    uv sync --extra dev

install-venv:
    python -m venv .venv && source .venv/bin/activate && pip install -e .

# Testing recipes
test:
    uv run pytest -q

test-verbose:
    uv run pytest -v

test-cov:
    uv run pytest --cov=opengovwelfaremanagement --cov-report=term-missing --cov-report=html --cov-report=xml

test-tox:
    tox -q -p auto

test-benchmark:
    uv run pytest -v tests/ -m benchmark --benchmark-only

test-property:
    uv run pytest -v tests/ -m property

# Code quality recipes
lint:
    uv run ruff check src/ tests/
    uv run black --check src/ tests/
    uv run isort --check-only src/ tests/

format:
    uv run black src/ tests/
    uv run isort src/ tests/
    uv run ruff check --fix src/ tests/

type-check:
    uv run mypy src/

type-check-pyright:
    uv run pyright src/

security:
    uv run bandit -r src/ -c pyproject.toml
    uv run safety check --json

secrets-scan:
    uv run detect-secrets scan --baseline .secrets.baseline

pre-commit:
    uv run pre-commit run --all-files

# Application recipes
run:
    uv run opengov-welfaremanagement serve --host 127.0.0.1 --port 8000

tui:
    uv run opengov-welfaremanagement-tui

serve:
    just run

datasette:
    uv run opengov-welfaremanagement serve-datasette --host 127.0.0.1 --port 8001

# Database recipes
db-init:
    uv run opengov-welfaremanagement db init

db-seed:
    uv run opengov-welfaremanagement db seed

db-reset:
    uv run opengov-welfaremanagement db init --drop-existing
    uv run opengov-welfaremanagement db seed

# Docker recipes
docker-build:
    docker build --target runtime -t opengovwelfaremanagement:latest .

docker-build-dev:
    docker build --target builder -t opengovwelfaremanagement:dev .

docker-run:
    docker run --rm -p 8000:8000 -p 8001:8001 opengovwelfaremanagement:latest

docker-compose-up:
    docker compose up -d

docker-compose-down:
    docker compose down

docker-compose-logs:
    docker compose logs -f

# Documentation recipes
docs:
    cd docs && uv run mkdocs build --clean

docs-serve:
    cd docs && uv run mkdocs serve

# Ollama recipes
ollama-models:
    llm models

ollama-pull MODEL="llama3":
    llm install llm-ollama
    llm -m ollama:{{MODEL}}

# LLM recipes
llm-query PROMPT:
    llm -m ollama:llama3 "{{PROMPT}}"

# Cleanup recipes
clean:
    rm -rf build/ dist/ *.egg-info/ .eggs/
    rm -rf .pytest_cache/ .mypy_cache/ .ruff_cache/ .tox/ .coverage htmlcov/
    find . -type d -name __pycache__ -exec rm -rf {} +
    find . -type f -name '*.pyc' -delete
    find . -type f -name '*.pyo' -delete
    find . -type f -name '*.egg' -delete

clean-data:
    #!/usr/bin/env zsh
    echo "WARNING: This will delete the database!"
    read "response?Are you sure? [y/N] "
    if [[ "$response" =~ ^[Yy]$ ]]; then
        rm -rf data/*.db data/*.sqlite data/*.sqlite3
        echo "Data cleaned"
    fi

# Development workflow recipes
dev-setup: install-dev db-init db-seed
    @echo "Development environment ready!"
    @echo "Run 'just run' to start the server or 'just tui' for the Terminal UI"

dev-reset: clean-data clean dev-setup

# CI/CD recipes
ci-test: lint type-check test-cov

ci-full: ci-test security

# Release recipes
build:
    uv run hatch build

publish-test: build
    uv run hatch publish -r test

publish: build
    uv run hatch publish

# Hatch environment recipes
hatch-test:
    hatch run test:pytest

hatch-lint:
    hatch run lint:check

hatch-docs:
    hatch run docs:build

# Lock file generation recipes
lock:
    uv lock

lock-update:
    uv lock --upgrade

# SBOM generation recipe
sbom:
    uv export --format requirements.txt > sbom-requirements.txt
    @echo "SBOM generated: sbom-requirements.txt"

# Vulnerability scanning recipe
scan:
    docker run --rm -v $(pwd):/scan aquasec/trivy fs --security-checks vuln,config /scan

# All-in-one recipes
all: clean install-dev lint type-check test

verify: ci-full
    @echo "All checks passed!"
