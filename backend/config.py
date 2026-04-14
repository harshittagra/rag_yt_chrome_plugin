"""
config.py — Central Configuration Server
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

def validate_config():
    if not GROQ_API_KEY:
        print("❌ ERROR: GROQ_API_KEY not found!")
        sys.exit(1)
    if not PINECONE_API_KEY or not PINECONE_INDEX_NAME:
        print("❌ ERROR: Pinecone credentials missing!")
        sys.exit(1)
    print("✅ Configuration validated — API keys found.")

# LLM & Embeddings Settings
LLM_MODEL_NAME = "llama-3.1-8b-instant"
LLM_TEMPERATURE = 0.2
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# Chunking Settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVER_K = 4
