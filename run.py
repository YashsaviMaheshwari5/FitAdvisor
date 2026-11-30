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

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
