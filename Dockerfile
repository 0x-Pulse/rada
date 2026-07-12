FROM python:3.12-slim

WORKDIR /app

# System deps kept minimal; Streamlit + pandas + plotly don't need much.
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY core/ core/
COPY app.py .
COPY pages/ pages/
COPY ingest_api.py .
COPY .streamlit/ .streamlit/

# Data is mounted at runtime, not baked into the image -- see docker-compose.yml
RUN mkdir -p data config

EXPOSE 8501
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
    CMD curl -f http://localhost:8501/_stcore/health || curl -f http://localhost:8000/health || exit 1

# Default command runs the dashboard. docker-compose overrides this for
# the ingestion API service -- see docker-compose.yml.
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
