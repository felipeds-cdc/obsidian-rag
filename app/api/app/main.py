from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import requests
from .config import settings
from .rag import search_similar_chunks, assemble_context

app = FastAPI(title="Obsidian RAG API")

# load embedding model once
EMB_MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
embedder = SentenceTransformer(EMB_MODEL_NAME)

# load FAISS index and metadata
INDEX_PATH = os.getenv("VECTORDIR", "/data/vectorstore")
INDEX_FILE = os.path.join(INDEX_PATH, "faiss.index")
META_FILE = os.path.join(INDEX_PATH, "metadata.json")

if not os.path.exists(INDEX_PATH):
    os.makedirs(INDEX_PATH, exist_ok=True)

index = None
metadata = []
if os.path.exists(INDEX_FILE) and os.path.exists(META_FILE):
    try:
        index = faiss.read_index(INDEX_FILE)
        with open(META_FILE, "r", encoding="utf-8") as f:
            metadata = json.load(f)
    except Exception as e:
        print("Failed to load index:", e)

class QueryRequest(BaseModel):
    question: str
    top_k: Optional[int] = int(os.getenv("TOP_K", "4"))

class ReindexResponse(BaseModel):
    status: str
    details: Optional[str] = None

@app.get("/health")
def health():
    return {"status": "ok", "index_loaded": index is not None, "metadata_count": len(metadata)}

@app.post("/reindex", response_model=ReindexResponse)
def reindex():
    # call indexer service by running indexer container, but here we assume indexer wrote to vectorstore.
    # Simple health: check files exist; return instruction to run indexer if missing.
    if os.path.exists(INDEX_FILE) and os.path.exists(META_FILE):
        # reload
        global index, metadata
        index = faiss.read_index(INDEX_FILE)
        with open(META_FILE, "r", encoding="utf-8") as f:
            metadata = json.load(f)
        return {"status": "ok", "details": f"reloaded index with {len(metadata)} chunks"}
    else:
        return {"status": "no-index", "details": "Index not found. Run the indexer (see README)."}

@app.post("/query")
def query(req: QueryRequest):
    if index is None:
        raise HTTPException(status_code=500, detail="Index not loaded. Reindex first.")

    q_emb = embedder.encode([req.question], show_progress_bar=False, convert_to_numpy=True)
    top_k = req.top_k or int(os.getenv("TOP_K", "4"))
    hits = search_similar_chunks(index, q_emb, top_k=top_k)
    ctx = assemble_context(hits, metadata, max_tokens=int(os.getenv("MAX_CONTEXT_TOKENS", "1500")))

    # build prompt (simple instruction template)
    prompt = (
        "You are a concise assistant that refines answers using the provided documents.\n\n"
        f"Context:\n{ctx}\n\n"
        f"Question: {req.question}\n\n"
        "Provide a concise, precise answer, citing sources (file and heading) when relevant.\n"
    )

    # call model service
    model_url = os.getenv("MODEL_SERVICE_URL", "http://model:8001/generate")
    try:
        resp = requests.post(model_url, json={"prompt": prompt, "max_tokens": 256}, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return {"answer": data.get("text", ""), "sources": [m["source"] for m in hits]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"model service error: {e}")