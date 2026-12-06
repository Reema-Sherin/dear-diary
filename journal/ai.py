import numpy as np
import requests

from .models import DiaryEntry, EntryEmbedding

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.2:3b"


def embed_text(text, kind="document"):
    # nomic-embed-text works best with these prefixes
    r = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": f"search_{kind}: {text}"},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["embeddings"][0]


def index_entry(entry):
    text = f"{entry.title}\n{entry.content}"[:3000]
    EntryEmbedding.objects.update_or_create(
        entry=entry, defaults={"vector": embed_text(text, "document")}
    )


def index_missing(user, limit=30):
    missing = DiaryEntry.objects.filter(user=user, embedding__isnull=True)[:limit]
    for entry in missing:
        index_entry(entry)


def find_similar(user, question, k=4):
    q = np.array(embed_text(question, "query"))
    q_norm = np.linalg.norm(q)
    scored = []
    for row in EntryEmbedding.objects.filter(entry__user=user).select_related("entry"):
        v = np.array(row.vector)
        denom = q_norm * np.linalg.norm(v)
        score = float(np.dot(q, v) / denom) if denom else 0.0
        scored.append((score, row.entry))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]