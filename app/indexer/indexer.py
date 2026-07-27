import os
import re
import json
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import yaml
from tqdm import tqdm
from utils import list_md_files, read_file, extract_frontmatter_and_body, chunk_text

VAULT = os.getenv("VAULT_PATH", "/vault")
VECTORDIR = os.getenv("VECTORDIR", "/data/vectorstore")
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "32"))

os.makedirs(VECTORDIR, exist_ok=True)

print("Loading embedding model:", MODEL_NAME)
embedder = SentenceTransformer(MODEL_NAME)

# gather docs
files = list(list_md_files(VAULT))
print(f"Found {len(files)} markdown files.")

metadatas = []
embeddings = []

for filepath in files:
    text = read_file(filepath)
    front, body = extract_frontmatter_and_body(text)
    # split by H1/H2/H3 headings
    chunks = chunk_text(body, max_words=300)
    for i, chunk in enumerate(chunks):
        meta = {
            "source": os.path.relpath(filepath, VAULT),
            "heading": chunk.get("heading", ""),
            "text": chunk.get("text", ""),
            "meta": front
        }
        metadatas.append(meta)

# compute embeddings in batches
dim = embedder.get_sentence_embedding_dimension()
vecs = np.zeros((len(metadatas), dim), dtype='float32')

for i in tqdm(range(0, len(metadatas), BATCH_SIZE)):
    batch = metadatas[i:i+BATCH_SIZE]
    texts = [m["text"] for m in batch]
    emb = embedder.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    vecs[i:i+len(batch)] = emb.astype('float32')

# create faiss index
index = faiss.IndexFlatL2(dim)
index.add(vecs)

# persist
index_path = os.path.join(VECTORDIR, "faiss.index")
meta_path = os.path.join(VECTORDIR, "metadata.json")
faiss.write_index(index, index_path)
with open(meta_path, "w", encoding="utf-8") as f:
    json.dump(metadatas, f, ensure_ascii=False, indent=2)

print("Indexing complete. Saved to", index_path)
print("Metadata saved to", meta_path)