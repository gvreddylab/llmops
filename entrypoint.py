import sys
import threading
import json
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

sys.path.insert(0, str(Path(__file__).parent))

# Start metrics HTTP server in this process before Streamlit takes over.
# Streamlit runs app/app.py in this same process so both share one registry.
from app.metrics import start_metrics_server
start_metrics_server(8000)

# Lightweight data-generation endpoint on port 8001.
# POST a JSON array of query strings to trigger real pipeline calls and
# populate metrics without needing a browser session.
_pipeline = None
_pipeline_lock = threading.Lock()


class _DataGenHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        global _pipeline
        try:
            length = int(self.headers.get('Content-Length', 0))
            queries = json.loads(self.rfile.read(length).decode()) if length else []
        except Exception:
            self.send_response(400)
            self.end_headers()
            return

        with _pipeline_lock:
            if _pipeline is None:
                from pipeline.pipeline import AnimeRecommendationPipeline
                _pipeline = AnimeRecommendationPipeline()

        from app.metrics import QUERY_COUNT, QUERY_LATENCY, ACTIVE_QUERIES
        import time

        results = []
        for q in queries:
            ACTIVE_QUERIES.inc()
            start = time.time()
            try:
                result = _pipeline.recommend(q)
                QUERY_COUNT.labels(status='success').inc()
                results.append(result[:120])
            except Exception as e:
                QUERY_COUNT.labels(status='error').inc()
                results.append(f"error: {e}")
            finally:
                QUERY_LATENCY.observe(time.time() - start)
                ACTIVE_QUERIES.dec()

        body = json.dumps(results).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


_gen_server = HTTPServer(('', 8001), _DataGenHandler)
threading.Thread(target=_gen_server.serve_forever, daemon=True).start()

from streamlit.web import bootstrap
bootstrap.run(
    main_script_path='app/app.py',
    is_hello=False,
    args=[],
    flag_options={
        'server.port': 8501,
        'server.address': '0.0.0.0',
        'server.headless': True,
    },
)
