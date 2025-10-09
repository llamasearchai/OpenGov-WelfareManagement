# Repository Guidelines

## Project Structure & Module Organization
- Source: `src/opengovwelfaremanagement/`
  - `core/` (settings, database), `services/` (AI, LLM), `web/` (FastAPI app), `storage/` (SQLite access), `agents/`, `utils/`, `models/`, `cli.py` (Typer CLI).
- Tests: `tests/` (pytest; files `test_*.py`).
- Data: `data/` (local SQLite `opengovwelfaremanagement.db`).
- Docs and config: `docs/`, `pyproject.toml`, `.pre-commit-config.yaml`.

## Build, Test, and Development Commands
- Create env and install (dev): `uv venv && uv sync --extra dev` or `pip install -e .[dev]`.
- Lint/format/type: `ruff check .`, `black src/`, `isort src/`, `mypy src/`.
- Run tests with coverage: `pytest` (threshold 85%); HTML at `htmlcov/`.
- CLI help: `opengov-welfaremanagement --help`.
- Initialize DB: `opengov-welfaremanagement db init` (add `--drop-existing` to reset) and optionally `opengov-welfaremanagement db seed`.
- Run API locally: `opengov-welfaremanagement serve` (docs at `/docs`).
- Datasette dashboard: `opengov-welfaremanagement serve-datasette`.

## Coding Style & Naming Conventions
- Python 3.11+, type hints required (mypy strict). Line length 88.
- Tools: Black (format), Isort (profile=black), Ruff (E,F,I,N,B,C4,UP,SIM), Mypy.
- Naming: modules/files `snake_case.py`; classes `PascalCase`; functions/vars `snake_case`.
- Run pre-commit locally: `pre-commit install && pre-commit run -a`.

## Testing Guidelines
- Frameworks: pytest, pytest-asyncio, pytest-cov.
- Locations/patterns: `tests/test_*.py`, classes `Test*`, functions `test_*`.
- Markers: `unit`, `integration`, `slow` (see `pyproject.toml`). Example: `pytest -m "not slow"`.
- Coverage: enforced at 85% (`--cov=opengovwelfaremanagement`).

## Commit & Pull Request Guidelines
- Commits: imperative, concise. Prefer prefixes like `Add:`, `Fix:`, `Refactor:` (consistent with history). Group related changes.
- PRs: clear description, linked issues, test evidence (coverage/snippets), and any API/CLI screenshots when relevant. Ensure lint, type-checks, and tests pass.

## Security & Configuration Tips
- Environment: set `OPENAI_API_KEY` for OpenAI, `OPENGOVWELFAREMANAGEMENT_DATABASE_URL` for DB (defaults to `sqlite:///data/opengovwelfaremanagement.db`). `.env` supported via pydantic-settings.
- API auth: obtain JWT via `POST /token` (username `admin`, password `admin123` in dev); pass `Authorization: Bearer <token>` to protected endpoints.
- CORS and security headers are enforced; restrict origins and rotate `SECRET_KEY` in production.

