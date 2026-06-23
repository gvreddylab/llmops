import time
from app.metrics import (
    QUERY_COUNT, QUERY_LATENCY, LLM_LATENCY,
    RETRIEVAL_LATENCY, RETRIEVAL_DOCS,
    ACTIVE_QUERIES, ERROR_COUNT,
    LLM_TOKENS_INPUT, LLM_TOKENS_OUTPUT,
    start_metrics_server
)

def track_query(func):
    """Decorator to track query metrics"""
    def wrapper(*args, **kwargs):
        ACTIVE_QUERIES.inc()
        start = time.time()
        try:
            result = func(*args, **kwargs)
            QUERY_COUNT.labels(status='success').inc()
            return result
        except Exception as e:
            QUERY_COUNT.labels(status='error').inc()
            ERROR_COUNT.labels(type='query_error').inc()
            raise e
        finally:
            QUERY_LATENCY.observe(time.time() - start)
            ACTIVE_QUERIES.dec()
    return wrapper

def track_retrieval(query, retriever):
    """Track ChromaDB retrieval metrics"""
    start = time.time()
    try:
        docs = retriever.get_relevant_documents(query)
        RETRIEVAL_LATENCY.observe(time.time() - start)
        RETRIEVAL_DOCS.observe(len(docs))
        return docs
    except Exception as e:
        ERROR_COUNT.labels(type='retrieval_error').inc()
        raise e

def track_llm_call(llm, prompt):
    """Track LLM call metrics"""
    start = time.time()
    try:
        response = llm.invoke(prompt)
        LLM_LATENCY.observe(time.time() - start)
        # Track tokens if available
        if hasattr(response, 'usage_metadata'):
            LLM_TOKENS_INPUT.inc(response.usage_metadata.get('input_tokens', 0))
            LLM_TOKENS_OUTPUT.inc(response.usage_metadata.get('output_tokens', 0))
        return response
    except Exception as e:
        ERROR_COUNT.labels(type='llm_error').inc()
        raise e
