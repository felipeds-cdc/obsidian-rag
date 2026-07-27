import os
class Settings:
    VAULT_PATH = os.getenv("VAULT_PATH", "/vault")
    VECTORDIR = os.getenv("VECTORDIR", "/data/vectorstore")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

settings = Settings()