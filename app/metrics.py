from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time

# Query metrics
QUERY_COUNT = Counter(
    'llmops_query_total',
    'Total number of queries',
    ['status']  # success/error
)

QUERY_LATENCY = Histogram(
    'llmops_query_duration_seconds',
    'Query latency in seconds',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0]
)

# LLM metrics
LLM_TOKENS_INPUT = Counter(
    'llmops_llm_tokens_input_total',
    'Total input tokens sent to LLM'
)

LLM_TOKENS_OUTPUT = Counter(
    'llmops_llm_tokens_output_total',
    'Total output tokens from LLM'
)

LLM_LATENCY = Histogram(
    'llmops_llm_duration_seconds',
    'LLM API call latency',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)

# Retrieval metrics
RETRIEVAL_LATENCY = Histogram(
    'llmops_retrieval_duration_seconds',
    'Vector DB retrieval latency',
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0]
)

RETRIEVAL_DOCS = Histogram(
    'llmops_retrieval_docs_count',
    'Number of documents retrieved',
    buckets=[1, 2, 3, 5, 10]
)

# Active queries
ACTIVE_QUERIES = Gauge(
    'llmops_active_queries',
    'Currently processing queries'
)

# Error metrics
ERROR_COUNT = Counter(
    'llmops_errors_total',
    'Total errors',
    ['type']  # llm_error/retrieval_error/timeout
)

def start_metrics_server(port=8000):
    """Start Prometheus metrics server"""
    start_http_server(port)
    print(f"✅ Metrics server started on port {port}")
