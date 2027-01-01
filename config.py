
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# ==========================================
# DOCUMENT CONFIGURATION (EXISTING RAG)
# ==========================================

CORPUS_DIR = "./corpus"

VECTORS_PATH = "vectors.npy"
CHUNKS_PATH = "chunks.json"

MIN_SCORE = 0.3
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K = 3

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# ==========================================
# LLM CONFIGURATION
# ==========================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Keep your existing Groq model
LLM_MODEL = "openai/gpt-oss-20b"


# ==========================================
# WEB SEARCH CONFIGURATION
# ==========================================

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DATABASE_PATH = "./database/agentic_rag.db"
