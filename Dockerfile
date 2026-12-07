FROM python:3.11-slim

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency specifications
COPY requirements.txt .

# Install python packages
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir fastapi uvicorn pydantic python-dotenv google-genai requests

# Copy source code and database
COPY api/ ./api/
COPY engine/ ./engine/
COPY database/ ./database/
COPY data/exports/ ./data/exports/

# Set environment defaults
ENV PORT=8000
ENV HOST=0.0.0.0
ENV DB_PATH=/app/database/bau_research.db
ENV CORS_ORIGINS="*"

EXPOSE 8000

# Run FastAPI ASGI server
CMD ["sh", "-c", "uvicorn api.main:app --host ${HOST} --port ${PORT}"]
