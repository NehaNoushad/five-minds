import os
import sys

# app.py lives one folder up. Add that folder to Python's search path so we
# can import it, then hand Vercel our existing Flask app unchanged.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402  (import must come after the sys.path line)
