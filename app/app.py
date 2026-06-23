import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from pipeline.pipeline import AnimeRecommendationPipeline
from dotenv import load_dotenv
import threading
import time

# Start Prometheus metrics server inline
try:
    from prometheus_client import start_http_server, Counter, Histogram, Gauge

    QUERY_COUNT = Counter('llmops_query_total', 'Total queries', ['status'])
    QUERY_LATENCY = Histogram('llmops_query_duration_seconds', 'Query latency')
    ACTIVE_QUERIES = Gauge('llmops_active_queries', 'Active queries')

    threading.Thread(
        target=lambda: start_http_server(8000),
        daemon=True
    ).start()
    print("✅ Metrics server started on port 8000")
except Exception as e:
    print(f"⚠️ Metrics failed: {e}")
    QUERY_COUNT = None
    QUERY_LATENCY = None
    ACTIVE_QUERIES = None

st.set_page_config(page_title="Anime Recommender", layout="wide")
load_dotenv()

@st.cache_resource
def init_pipeline():
    return AnimeRecommendationPipeline()

pipeline = init_pipeline()
st.title("Anime Recommender System")
query = st.text_input("Enter your anime preferences eg. : light hearted anime with school settings")

if query:
    if ACTIVE_QUERIES:
        ACTIVE_QUERIES.inc()
    start = time.time()
    with st.spinner("Fetching recommendations for you....."):
        try:
            response = pipeline.recommend(query)
            if QUERY_COUNT:
                QUERY_COUNT.labels(status='success').inc()
            st.markdown("### Recommendations")
            st.write(response)
        except Exception as e:
            if QUERY_COUNT:
                QUERY_COUNT.labels(status='error').inc()
            st.error(f"Error: {e}")
        finally:
            if QUERY_LATENCY:
                QUERY_LATENCY.observe(time.time() - start)
            if ACTIVE_QUERIES:
                ACTIVE_QUERIES.dec()
