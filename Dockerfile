## Parent image
FROM python:3.12-slim

## Essential environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

## Work directory inside the docker container
WORKDIR /app

## Installing system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

## Install dependencies first (better layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

## Copy project files
COPY . .

## Install the package
RUN pip install --no-cache-dir -e .

## Build the vector store (runs once at image build time)
RUN python pipeline/build_pipeline.py

# Used PORTS
EXPOSE 8501 8000

# Start metrics server as a background process, then run Streamlit in foreground
CMD ["sh", "-c", "python -c 'from app.metrics import start_metrics_server; import signal; start_metrics_server(8000); signal.pause()' & streamlit run app/app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true"]
