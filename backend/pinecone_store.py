"""
pinecone_store.py — Pinecone Vector Store integration with Smart Caching
========================================================================
Instead of ChromaDB Collections, we use Pinecone 'namespaces'.
Each video gets its own namespace inside the 'yt' index.
"""

from __future__ import annotations
import logging
import os
from pinecone import Pinecone
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_core.documents import Document

from config import EMBEDDING_MODEL_NAME, PINECONE_API_KEY, PINECONE_INDEX_NAME, RETRIEVER_K

logger = logging.getLogger(__name__)

_embeddings = None
_pc = None

def _get_embeddings():
    global _embeddings
    if _embeddings is None:
        logger.info(f"Loading local embeddings: {EMBEDDING_MODEL_NAME}")
        _embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    return _embeddings

def get_pinecone_retriever(video_id: str, chunks: list[Document] = None):
    embeddings = _get_embeddings()
    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(PINECONE_INDEX_NAME)
    
    # Check if namespace exists in the index to skip re-embedding
    stats = index.describe_index_stats()
    namespaces = stats.get("namespaces", {})
    
    vectorstore = PineconeVectorStore(
        index=index,
        embedding=embeddings,
        namespace=video_id,
        text_key="text"
    )

    if video_id in namespaces and namespaces[video_id]["vector_count"] > 0:
        logger.info(f"✅ Found cached transcript in Pinecone (namespace '{video_id}')")
    elif chunks:
        logger.info(f"Uploading {len(chunks)} chunks to Pinecone namespace '{video_id}'...")
        vectorstore.add_documents(chunks)
        logger.info("✅ Upload complete.")
    else:
        raise ValueError("No cached data and no chunks provided to upload.")

    return vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": RETRIEVER_K})
