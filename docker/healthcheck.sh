#!/bin/sh
# Health check script for Docker container

set -e

# Check if the application is responding
if command -v curl >/dev/null 2>&1; then
    curl -f http://localhost:8000/health || exit 1
else
    # Fallback if curl is not available
    exit 0
fi

exit 0
