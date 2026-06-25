import time
from langchain.chains import RetrievalQA
from langchain_groq import ChatGroq
from langchain.callbacks.base import BaseCallbackHandler
from src.prompt_template import get_anime_prompt
from app.metrics import (
    LLM_LATENCY, LLM_TOKENS_INPUT, LLM_TOKENS_OUTPUT,
    LLM_TOKEN_COST, ERROR_COUNT
)

# llama-3.1-8b-instant on Groq: $0.05/1M input, $0.08/1M output
_COST_PER_INPUT_TOKEN = 0.05 / 1_000_000
_COST_PER_OUTPUT_TOKEN = 0.08 / 1_000_000


class _MetricsCallback(BaseCallbackHandler):
    def __init__(self):
        self._start: float | None = None

    def on_llm_start(self, serialized, prompts, **kwargs):
        self._start = time.time()

    def on_llm_end(self, response, **kwargs):
        if self._start is not None:
            LLM_LATENCY.observe(time.time() - self._start)
            self._start = None

        usage = {}
        if response.llm_output:
            usage = response.llm_output.get('token_usage', {})

        input_tokens = usage.get('prompt_tokens', 0)
        output_tokens = usage.get('completion_tokens', 0)

        if input_tokens:
            LLM_TOKENS_INPUT.inc(input_tokens)
        if output_tokens:
            LLM_TOKENS_OUTPUT.inc(output_tokens)

        cost = input_tokens * _COST_PER_INPUT_TOKEN + output_tokens * _COST_PER_OUTPUT_TOKEN
        if cost > 0:
            LLM_TOKEN_COST.inc(cost)

    def on_llm_error(self, error, **kwargs):
        self._start = None
        ERROR_COUNT.labels(type='llm_error').inc()


class AnimeRecommender:
    def __init__(self, retriever, api_key: str, model_name: str):
        self._callback = _MetricsCallback()
        self.llm = ChatGroq(
            api_key=api_key,
            model=model_name,
            temperature=0,
            callbacks=[self._callback]
        )
        self.prompt = get_anime_prompt()

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt}
        )

    def get_recommendation(self, query: str):
        result = self.qa_chain({"query": query})
        return result['result']
