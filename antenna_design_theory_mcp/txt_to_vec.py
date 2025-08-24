import os
import json
import uuid
import time
from pathlib import Path
from typing import List, Tuple
import numpy as np
from fastembed import TextEmbedding

# Predefined parameters
INPUT_PATH = "./antenna_design_theory_mcp/antenna_design_theory_all.txt"  # Path to input .txt file
STORE_PATH = "./hfss_kb_fast"  # Path to store embeddings and metadata
MAX_CHARS = 1000  # Maximum characters per chunk
OVERLAP = 150  # Overlap characters between chunks
EMBED_MODEL = "BAAI/bge-small-en-v1.5"  # Embedding model name

def read_text(file_path: Path) -> str:
    """Read and clean text from a file, normalizing newlines and spaces."""
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = " ".join(text.split())
    return text.strip()

def split_chunks(text: str, max_chars: int = 800, overlap: int = 120) -> List[Tuple[str, int, int]]:
    """Split text into chunks with specified max length and overlap."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current_chunk, current_start, position = [], "", 0, 0
    for paragraph in paragraphs:
        if not current_chunk:
            current_start = position
        if len(current_chunk) + len(paragraph) + 2 <= max_chars:
            current_chunk = (current_chunk + "\n\n" + paragraph) if current_chunk else paragraph
        else:
            if current_chunk:
                chunks.append((current_chunk, current_start, current_start + len(current_chunk)))
                carry = current_chunk[-overlap:] if overlap and len(current_chunk) > overlap else ""
                current_chunk = (carry + "\n\n" + paragraph).strip() if carry else paragraph
                current_start = (current_start + len(current_chunk) - len(paragraph)) if carry else position
            else:
                start = 0
                while start < len(paragraph):
                    end = min(start + max_chars, len(paragraph))
                    chunks.append((paragraph[start:end], position + start, position + end))
                    start += max_chars - overlap if overlap else max_chars
        position += len(paragraph) + 2
    if current_chunk:
        chunks.append((current_chunk, current_start, current_start + len(current_chunk)))
    return chunks

def embed_texts(texts: List[str], model_name: str = "BAAI/bge-small-en-v1.5") -> np.ndarray:
    """Generate normalized embeddings for a list of texts using fastembed."""
    embedding_model = TextEmbedding(model_name=model_name)
    embeddings = np.vstack(list(embedding_model.embed(texts))).astype("float32")
    embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-12
    return embeddings

def save_store(store_path: Path, embeddings: np.ndarray, chunks: List[dict], metadata: dict):
    """Save embeddings, chunks, and metadata to the specified store directory."""
    store_path.mkdir(parents=True, exist_ok=True)
    np.save(store_path / "embeddings.npy", embeddings)
    with (store_path / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    (store_path / "meta.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

def ingest_file(input_path: str, store_path: str, max_chars: int, overlap: int, embed_model: str):
    """Process a text file, chunk it, vectorize, and store the knowledge base."""
    input_path = Path(input_path).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    
    # Read and clean text
    text = read_text(input_path)
    
    # Split into chunks
    chunks = split_chunks(text, max_chars=max_chars, overlap=overlap)
    chunk_data = [
        {"id": str(uuid.uuid4()), "source": input_path.name, "start": start, "end": end, "text": chunk}
        for chunk, start, end in chunks
    ]
    
    # Generate embeddings
    embeddings = embed_texts([chunk["text"] for chunk in chunk_data], model_name=embed_model)
    
    # Create metadata
    metadata = {
        "created_at": int(time.time()),
        "embed_mode": "local",
        "embed_model": embed_model,
        "num_chunks": len(chunks),
        "dim": int(embeddings.shape[1])
    }
    
    # Save to store
    save_store(Path(store_path), embeddings, chunk_data, metadata)
    print(f"Knowledge base saved to {store_path}: {len(chunks)} chunks, embedding dim={embeddings.shape[1]}")

if __name__ == "__main__":
    ingest_file(INPUT_PATH, STORE_PATH, MAX_CHARS, OVERLAP, EMBED_MODEL)