from prometheus_client import Counter, Histogram, Gauge, start_http_server

QUERY_COUNT = Counter(
    'llmops_query_total',
    'Total number of queries',
    ['status']
)

QUERY_LATENCY = Histogram(
    'llmops_query_duration_seconds',
    'Query latency in seconds',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0]
)

LLM_TOKENS_INPUT = Counter(
    'llmops_llm_tokens_input_total',
    'Total input tokens sent to LLM'
)

LLM_TOKENS_OUTPUT = Counter(
    'llmops_llm_tokens_output_total',
    'Total output tokens from LLM'
)

LLM_TOKEN_COST = Counter(
    'llmops_llm_token_cost_dollars_total',
    'Cumulative LLM token cost in USD'
)

LLM_LATENCY = Histogram(
    'llmops_llm_duration_seconds',
    'LLM API call latency',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)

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

ACTIVE_QUERIES = Gauge(
    'llmops_active_queries',
    'Currently processing queries'
)

ERROR_COUNT = Counter(
    'llmops_errors_total',
    'Total errors',
    ['type']
)

def start_metrics_server(port=8000):
    start_http_server(port)
    print(f"✅ Metrics server started on port {port}")
