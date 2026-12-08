FROM python:3.12-slim

# Python configuration
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/src \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

WORKDIR /app

# Install Poetry
RUN pip install --no-cache-dir poetry

# Copy dependency definitions first
COPY pyproject.toml poetry.lock ./

# Install application dependencies
RUN poetry install --only main --no-root --no-ansi

# Copy application source
COPY src/ ./src/
COPY requirements/ ./requirements/
COPY streamlit_app.py ./

# Create output directory
RUN mkdir -p /app/generated

# Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health')" || exit 1

# Start application
CMD ["poetry", "run", "streamlit", "run", "streamlit_app.py", \
     "--server.address=0.0.0.0", \
     "--server.port=8501", \
     "--server.headless=true"]