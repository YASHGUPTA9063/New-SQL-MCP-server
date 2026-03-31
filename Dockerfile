FROM python:3.11-slim

# Install uv from the official image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Enable bytecode compilation
ENV UV_COMPILE_BYTECODE=1
# Make uv sync create the venv cleanly
ENV UV_LINK_MODE=copy

# Optimize caching by copying requirement files first
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# Copy project source code
COPY src/ ./src/
COPY server.py db.py README.md ./
# Install the project itself
RUN uv sync --frozen --no-dev

# Expose the Streamable HTTP port
EXPOSE 5222

# Ensure proper behavior for stdout/stderr
ENV PYTHONUNBUFFERED=1

# Use uv run to execute the app from the virtual environment
# The default command runs the server with authentication enabled.
# To disable authentication, you can pass `--no-auth` to the docker run command.
ENTRYPOINT ["uv", "run", "python", "server.py"]
