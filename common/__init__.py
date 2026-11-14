"""Shared code. Importing it loads the repo's .env (API key, model) so every script sees the same settings."""
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'), override=True)
