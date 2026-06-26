import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Start metrics HTTP server in this process before Streamlit takes over.
# When Streamlit later runs app/app.py, it imports app.metrics from the
# same module cache, so all metric objects and the HTTP server share one registry.
from app.metrics import start_metrics_server
start_metrics_server(8000)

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
