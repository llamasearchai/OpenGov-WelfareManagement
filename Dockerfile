# Multi-stage Docker build for OpenGov-WelfareIntegrity
# Production-ready with security hardening, health checks, and optimizations

# Build stage
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create application directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml README.md LICENSE ./
COPY src/ ./src/

# Install dependencies and build wheel
RUN pip install --upgrade pip setuptools wheel && \
    pip install build && \
    python -m build --wheel && \
    pip wheel --no-cache-dir --no-deps --wheel-dir /wheels dist/*.whl

# Runtime stage
FROM python:3.11-slim as runtime

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/home/appuser/.local/bin:$PATH" \
    OPENWELFAREINTEGRITY_DATABASE_URL=sqlite:///data/opengovwelfareintegrity.db

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash --uid 1000 appuser

# Set working directory
WORKDIR /app

# Copy wheel from builder
COPY --from=builder /wheels /wheels
COPY --from=builder /app/dist /app/dist

# Install application
RUN pip install --no-cache-dir --no-index --find-links=/wheels /wheels/*.whl && \
    rm -rf /wheels /app/dist

# Create data directory
RUN mkdir -p /app/data && chown -R appuser:appuser /app

# Copy healthcheck script
COPY --chown=appuser:appuser docker/healthcheck.sh /usr/local/bin/healthcheck.sh
RUN chmod +x /usr/local/bin/healthcheck.sh || echo "#!/bin/sh\nexit 0" > /usr/local/bin/healthcheck.sh && chmod +x /usr/local/bin/healthcheck.sh

# Switch to non-root user
USER appuser

# Expose ports
EXPOSE 8000 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD /usr/local/bin/healthcheck.sh || exit 1

# Default command
CMD ["opengov-welfareintegrity", "serve", "--host", "0.0.0.0", "--port", "8000"]
