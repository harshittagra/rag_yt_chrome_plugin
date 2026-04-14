"""
server.py — FastAPI Backend
===========================
Runs locally, exposes /health, /load, and /ask endpoints for the Chrome Extension.
"""

import logging
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import validate_config
from utils import extract_video_id
from transcript_loader import fetch_transcript, fetch_video_title, chunk_transcript
from pinecone_store import get_pinecone_retriever
from rag_chain import build_chain, ask_question

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="YouTube RAG API")

# Allow Chrome Extension to call this local server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Let the extension connect from anywhere
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoData(BaseModel):
    url: str

class QuestionData(BaseModel):
    url: str
    question: str

# Keep chains cached in memory for fast conversations
session_chains = {}


@app.get("/health")
def health_check():
    """Simple health check so the extension can verify the server is running."""
    return {"status": "ok", "message": "YouTube RAG backend is running!"}


@app.on_event("startup")
def startup():
    logger.info("Validating configurations...")
    validate_config()


@app.post("/load")
def load_video(data: VideoData):
    """Fetches transcript, embeds to Pinecone, builds chain, returns video title."""
    try:
        t_start = time.time()
        video_id = extract_video_id(data.url)
        logger.info(f"Loading video: {video_id}")

        # Fetch title
        t0 = time.time()
        video_title = fetch_video_title(video_id)
        t_title = time.time() - t0

        # Fetch transcript
        t0 = time.time()
        transcript = fetch_transcript(video_id)
        t_transcript = time.time() - t0

        # Chunk
        t0 = time.time()
        chunks = chunk_transcript(transcript)
        t_chunk = time.time() - t0

        # Embed & store in Pinecone
        t0 = time.time()
        retriever = get_pinecone_retriever(video_id, chunks)
        t_embed = time.time() - t0

        chain = build_chain(retriever)
        session_chains[video_id] = chain
        t_total = time.time() - t_start

        logger.info(f"\n📊 LOAD PERFORMANCE — {video_id}")
        logger.info(f"   Title fetch:    {t_title:.2f}s")
        logger.info(f"   Transcript:     {t_transcript:.2f}s")
        logger.info(f"   Chunking:       {t_chunk:.3f}s ({len(chunks)} chunks)")
        logger.info(f"   Pinecone embed: {t_embed:.2f}s")
        logger.info(f"   ⏱ TOTAL:        {t_total:.2f}s")
        logger.info(f"   Transcript length: {len(transcript)} chars")

        return {
            "status": "success",
            "video_id": video_id,
            "video_title": video_title,
            "chunks": len(chunks),
            "load_time_s": round(t_total, 2),
        }
    except Exception as e:
        logger.error(f"Error loading video: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask")
def ask(data: QuestionData):
    """Answers a question using the RAG chain."""
    try:
        t_start = time.time()
        video_id = extract_video_id(data.url)

        if video_id not in session_chains:
            t0 = time.time()
            retriever = get_pinecone_retriever(video_id, None)
            session_chains[video_id] = build_chain(retriever)
            logger.info(f"   Chain rebuild: {time.time() - t0:.2f}s")
        
        chain = session_chains[video_id]

        t0 = time.time()
        answer = ask_question(chain, data.question)
        t_answer = time.time() - t0
        t_total = time.time() - t_start

        logger.info(f"\n📊 ASK PERFORMANCE")
        logger.info(f"   Question: {data.question[:60]}...")
        logger.info(f"   Retrieval + LLM: {t_answer:.2f}s")
        logger.info(f"   ⏱ TOTAL:         {t_total:.2f}s")
        logger.info(f"   Answer length:   {len(answer)} chars")

        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
