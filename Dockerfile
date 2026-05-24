FROM python:3.11-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Copy dependency files first for layer caching
COPY pyproject.toml ./
COPY src/ src/

# Install the package (no dev extras)
RUN uv sync --no-dev

# Default: run the bot once; override CMD for scheduling
CMD ["uv", "run", "autoreport-bot", "run", "--config", "/config/config.yaml"]
