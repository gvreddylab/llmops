import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
from pipeline.pipeline import AnimeRecommendationPipeline
from dotenv import load_dotenv
import time

from app.metrics import QUERY_COUNT, QUERY_LATENCY, ACTIVE_QUERIES, start_metrics_server

st.set_page_config(page_title="Anime Recommender", layout="wide")
load_dotenv()

@st.cache_resource
def _start_metrics():
    start_metrics_server(8000)

@st.cache_resource
def init_pipeline():
    return AnimeRecommendationPipeline()

_start_metrics()

pipeline = init_pipeline()
st.title("Anime Recommender System")
query = st.text_input("Enter your anime preferences eg. : light hearted anime with school settings")

if query:
    ACTIVE_QUERIES.inc()
    start = time.time()
    with st.spinner("Fetching recommendations for you....."):
        try:
            response = pipeline.recommend(query)
            QUERY_COUNT.labels(status='success').inc()
            st.markdown("### Recommendations")
            st.write(response)
        except Exception as e:
            QUERY_COUNT.labels(status='error').inc()
            st.error(f"Error: {e}")
        finally:
            QUERY_LATENCY.observe(time.time() - start)
            ACTIVE_QUERIES.dec()
