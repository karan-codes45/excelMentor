import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE = Path(__file__).parent
DATA_DIR = BASE / "data"
INDEX_DIR = BASE / "vectorstore"
DB_PATH = BASE / "chat_logs.db"

EMBED_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 4
MIN_SCORE = 0.30  # cosine similarity; re-check with eval.py

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
HISTORY_TURNS = 3  # kept small for Groq free-tier token limits
