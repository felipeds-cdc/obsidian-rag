import os
import re
import yaml

def list_md_files(vault_root):
    for root, dirs, files in os.walk(vault_root):
        for f in files:
            if f.lower().endswith(".md"):
                yield os.path.join(root, f)

def read_file(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

FRONT_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)

def extract_frontmatter_and_body(text):
    m = FRONT_RE.match(text)
    if m:
        front_text = m.group(1)
        try:
            front = yaml.safe_load(front_text)
        except Exception:
            front = {}
        body = text[m.end():]
    else:
        front = {}
        body = text
    return front, body

def chunk_text(md_text, max_words=300):
    # naive: split by headings, then by size
    lines = md_text.splitlines()
    chunks = []
    cur_heading = ""
    cur_text = []
    for line in lines:
        if line.strip().startswith("#"):
            # push previous
            if cur_text:
                chunks.extend(_split_words(" ".join(cur_text), cur_heading, max_words))
                cur_text = []
            cur_heading = line.strip()
        else:
            cur_text.append(line)
    if cur_text:
        chunks.extend(_split_words(" ".join(cur_text), cur_heading, max_words))
    return chunks

def _split_words(text, heading, max_words):
    words = text.split()
    out = []
    if len(words) <= max_words:
        out.append({"heading": heading, "text": text.strip()})
    else:
        # split into windows with overlap
        step = max_words // 2
        for i in range(0, len(words), step):
            part = " ".join(words[i:i+max_words]).strip()
            if part:
                out.append({"heading": heading, "text": part})
            if i + max_words >= len(words):
                break
    return out