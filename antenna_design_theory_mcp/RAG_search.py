
import json
import numpy as np
from pathlib import Path
from typing import List, Dict
from fastembed import TextEmbedding

def RAG_search(query: str, top_k: int = 3) -> List[Dict]:
    """
    Antenna design theory searching tool.

    
    Args:
        query (str): The query string to search for in the knowledge base, use English, no Chinese!
        top_k (int, optional): The number of text chunks to return. Defaults to 3.
        

    Returns:
        List[Dict]: A list of top_k dictionaries, each representing a text chunk with the
            following keys:
            - id (str): Unique identifier for the chunk.
            - source (str): Source filename of the chunk.
            - start (int): Starting character position in the original text.
            - end (int): Ending character position in the original text.
            - text (str): The text content of the chunk.

    Raises:
        FileNotFoundError: If the knowledge base directory or required files do not exist.
        ValueError: If top_k is less than 1 or exceeds the number of chunks in the knowledge base.
        RuntimeError: If the embedding model fails to process the query.

    
    """
    
    store_path = "D:/college activities/AI_for_Sci_Beijing/project/antenna_design_theory_mcp/hfss_kb_fast" 
    embed_model = "BAAI/bge-small-en-v1.5"
    # Validate inputs
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    
    # Load knowledge base
    store_path = Path(store_path)
    if not store_path.exists():
        raise FileNotFoundError(f"Knowledge base directory not found: {store_path}")
    
    embeddings, chunks, metadata = load_store(store_path)
    
    if top_k > len(chunks):
        raise ValueError(f"top_k ({top_k}) cannot exceed the number of chunks ({len(chunks)})")
    
    # Embed query
    try:
        query_vector = embed_texts([query], model_name=embed_model)[0]
    except Exception as e:
        raise RuntimeError(f"Failed to embed query with model {embed_model}: {str(e)}")
    
    # Compute cosine similarity and get top_k indices
    top_indices = topk(embeddings, query_vector, k=top_k)
    
    # Return top_k chunks
    return [chunks[int(i)] for i in top_indices]

def load_store(store_path: Path) -> tuple[np.ndarray, List[Dict], Dict]:
    """Load embeddings, chunks, and metadata from the knowledge base."""
    embeddings = np.load(store_path / "embeddings.npy")
    chunks = [json.loads(line) for line in (store_path / "chunks.jsonl").read_text(encoding="utf-8").splitlines()]
    metadata = json.loads((store_path / "meta.json").read_text(encoding="utf-8"))
    return embeddings, chunks, metadata

def embed_texts(texts: List[str], model_name: str = "BAAI/bge-small-en-v1.5") -> np.ndarray:
    """Generate normalized embeddings for a list of texts using fastembed."""
    embedding_model = TextEmbedding(model_name=model_name)
    embeddings = np.vstack(list(embedding_model.embed(texts))).astype("float32")
    embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-12
    return embeddings

def topk(db_vecs: np.ndarray, qvec: np.ndarray, k: int = 6) -> np.ndarray:
    """Compute cosine similarity between query vector and database vectors, return top k indices."""
    sims = db_vecs @ qvec.reshape(-1, 1)
    idx = np.argpartition(-sims.squeeze(1), kth=min(k-1, sims.shape[0]-1))[:k]
    idx = idx[np.argsort(-sims[idx].squeeze(1))]
    return idx



if __name__ == "__main__":
    print(RAG_search("a microstrip antenna, the matrial is FR4, working frequency is 2GHz, circular polarized.", top_k=6))
