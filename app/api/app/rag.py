from typing import List, Dict
import numpy as np

def search_similar_chunks(index, q_emb: np.ndarray, top_k: int = 4):
    # q_emb shape (1, dim)
    D, I = index.search(q_emb.astype('float32'), top_k)
    hits = []
    for dist, idx in zip(D[0], I[0]):
        hits.append({"id": int(idx), "score": float(dist)})
    return hits

def assemble_context(hits: List[Dict], metadata: List[Dict], max_tokens: int = 1500):
    # assemble textual context from metadata chunks in order
    parts = []
    tokens = 0
    for h in hits:
        mid = h["id"]
        if mid < 0 or mid >= len(metadata):
            continue
        meta = metadata[mid]
        text = meta.get("text", "")
        source = meta.get("source", "")
        part = f"FILE: {source}\n{meta.get('heading','')}\n{text}\n---\n"
        parts.append(part)
        tokens += len(part.split())
        if tokens > max_tokens:
            break
    return "\n".join(parts)