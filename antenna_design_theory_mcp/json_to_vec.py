
import json
import uuid
import time
from pathlib import Path
from typing import List, Dict
import numpy as np
from fastembed import TextEmbedding

def json_to_vectorstore(json_path: str, store_path: str, embed_model: str = "BAAI/bge-small-en-v1.5") -> None:
    """
    Vectorize pre-segmented text chunks from a JSON file and save as a knowledge base.

    This function reads a JSON file containing pre-segmented text chunks in the format
    {chunk1, chunk2, chunk3, ...}, converts each chunk into a high-dimensional vector
    using the specified embedding model, and saves the results as a knowledge base
    consisting of embeddings ('embeddings.npy'), chunk metadata ('chunks.jsonl'), and
    configuration metadata ('meta.json'). The JSON file is assumed to contain a list or
    dictionary of text strings, where each string is a pre-segmented chunk.

    Args:
        json_path (str): Path to the input JSON file containing pre-segmented text chunks.
        store_path (str): Path to the directory where the knowledge base will be saved.
        embed_model (str, optional): Name of the embedding model to use for vectorization.
            Defaults to "BAAI/bge-small-en-v1.5" (suitable for English text).

    Returns:
        None: The function saves the knowledge base to the specified store_path and prints
            a confirmation message with the number of chunks and embedding dimension.

    Raises:
        FileNotFoundError: If the JSON file or its parent directory does not exist.
        ValueError: If the JSON file is empty or contains invalid text chunks.
        RuntimeError: If the embedding model fails to process the text chunks.

    Example:
        >>> json_to_vectorstore(
        ...     json_path="./chunks.json",
        ...     store_path="./knowledge_base",
        ...     embed_model="BAAI/bge-small-en-v1.5"
        ... )
        Knowledge base saved to ./knowledge_base: 10 chunks, embedding dim=384
    """
    # Validate input path
    json_path = Path(json_path).expanduser().resolve()
    if not json_path.exists():
        raise FileNotFoundError(f"JSON file not found: {json_path}")

    # Read JSON file
    with json_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Extract text chunks (handle list or dict)
    if isinstance(data, list):
        chunks = [str(chunk).strip() for chunk in data if str(chunk).strip()]
    elif isinstance(data, dict):
        chunks = [str(chunk).strip() for chunk in data.values() if str(chunk).strip()]
    else:
        raise ValueError("JSON must contain a list or dictionary of text chunks")

    if not chunks:
        raise ValueError("No valid text chunks found in JSON file")

    # Create chunk metadata
    chunk_data = [
        {
            "id": str(uuid.uuid4()),
            "source": json_path.name,
            "start": i * 1000,  # Dummy start position (since no original text)
            "end": i * 1000 + len(chunk),  # Dummy end position
            "text": chunk
        }
        for i, chunk in enumerate(chunks)
    ]

    # Generate embeddings
    try:
        embeddings = embed_texts([chunk["text"] for chunk in chunk_data], model_name=embed_model)
    except Exception as e:
        raise RuntimeError(f"Failed to embed chunks with model {embed_model}: {str(e)}")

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

if __name__ == "__main__":
    # Example configuration
    JSON_PATH = "./chunks.json"
    STORE_PATH = "./knowledge_base"
    EMBED_MODEL = "BAAI/bge-small-en-v1.5"

    json_to_vectorstore(JSON_PATH, STORE_PATH, EMBED_MODEL)
