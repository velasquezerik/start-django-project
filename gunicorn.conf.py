"""Gunicorn reads this file from the folder it is started in. Command line options win over it."""
import os

# The port comes from PORT, as platforms that run containers set it
bind = f"0.0.0.0:{os.environ.get('PORT') or '8000'}"
