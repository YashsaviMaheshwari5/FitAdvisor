"""FitAdvisor Root Application Runner.

Launches the application by loading the backend module and starting the Flask server.
"""

import os
import sys

# Ensure backend directory is on Python module search path
BACKEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import app, create_table

# Initialize database collections and indexes on startup (works with both Gunicorn and direct execution)
try:
    create_table()
except Exception as _e:
    print(f"Notice: Database init check on startup: {_e}")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV") != "production"
    app.run(host="0.0.0.0", port=port, debug=debug)
