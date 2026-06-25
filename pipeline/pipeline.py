import time
from typing import Any, List

from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document
from langchain_core.callbacks.manager import CallbackManagerForRetrieverRun
from pydantic import ConfigDict, Field

from src.vector_store import VectorStoreBuilder
from src.recommender import AnimeRecommender
from config.config import GROQ_API_KEY, MODEL_NAME
from utils.logger import get_logger
from utils.custom_exception import CustomException
from app.metrics import RETRIEVAL_LATENCY, RETRIEVAL_DOCS, ERROR_COUNT

logger = get_logger(__name__)


class _InstrumentedRetriever(BaseRetriever):
    """BaseRetriever subclass that records retrieval latency and doc count."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    retriever: Any = Field(description="Wrapped retriever")

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> List[Document]:
        start = time.time()
        try:
            docs = self.retriever.get_relevant_documents(query)
            RETRIEVAL_LATENCY.observe(time.time() - start)
            RETRIEVAL_DOCS.observe(len(docs))
            return docs
        except Exception as e:
            ERROR_COUNT.labels(type='retrieval_error').inc()
            raise e


class AnimeRecommendationPipeline:
    def __init__(self, persist_dir="chroma_db"):
        try:
            logger.info("Initializing Recommendation Pipeline")

            vector_builder = VectorStoreBuilder(csv_path="", persist_dir=persist_dir)
            raw_retriever = vector_builder.load_vector_store().as_retriever()
            retriever = _InstrumentedRetriever(retriever=raw_retriever)

            self.recommender = AnimeRecommender(retriever, GROQ_API_KEY, MODEL_NAME)

            logger.info("Pipeline initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize pipeline: {str(e)}")
            raise CustomException("Error during pipeline initialization", e)

    def recommend(self, query: str) -> str:
        try:
            logger.info(f"Received query: {query}")
            recommendation = self.recommender.get_recommendation(query)
            logger.info("Recommendation generated successfully")
            return recommendation
        except Exception as e:
            logger.error(f"Failed to get recommendation: {str(e)}")
            raise CustomException("Error during getting recommendation", e)
