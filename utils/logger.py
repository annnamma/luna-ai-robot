"""
logger.py

Central logging system for Luna.
"""

import logging
import os

# Create logs folder if not exists
log_dir = os.path.join(os.path.dirname(__file__), "..", "data", "logs")
os.makedirs(log_dir, exist_ok=True)

log_file = os.path.join(log_dir, "luna.log")

# Configure logger
logger = logging.getLogger("Luna")
logger.setLevel(logging.INFO)

# File handler
file_handler = logging.FileHandler(log_file)
file_handler.setLevel(logging.INFO)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Format
formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(message)s"
)

file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# Add handlers
logger.addHandler(file_handler)
logger.addHandler(console_handler)