# llmops

AApp with LLM-powered RAG pipeline, Prometheus metrics, and Grafana dashboards to revie LLMOPS cost utilization.

## Prerequisites

- Python 3.12+, Docker, k3d + kubectl (for k8s)
- `GROQ_API_KEY` (get one at [console.groq.com](https://console.groq.com))

---

## Run Locally

```bash
# Install dependencies
pip install -r requirements.txt
pip install -e .

# Build vector store (one-time)
python pipeline/build_pipeline.py

# Set env var
export GROQ_API_KEY=your_key_here

# Start app
python entrypoint.py
```

App: http://localhost:8501 | Metrics: http://localhost:8000/metrics

---

## Run on Kubernetes (k3d)

```bash
# 1. Create cluster with port mappings
k3d cluster create llmops \
  --port "30090:30090@loadbalancer"

# 2. Build and import image
docker build -t llmops:latest .
k3d image import llmops:latest -c llmops

# 3. Create secrets
kubectl create secret generic llmops-secrets \
  --from-literal=GROQ_API_KEY=your_key_here

# 4. Deploy
kubectl apply -f k8s/llmops-k8s.yaml

# 5. Check pods are running
kubectl get pods
```

App: http://localhost:30090 | Metrics scraped by Prometheus on port 8000

### Teardown

```bash
k3d cluster delete llmops
```
