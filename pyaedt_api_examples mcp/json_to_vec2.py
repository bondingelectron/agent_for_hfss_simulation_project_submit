import json, os, time
import numpy as np
from typing import List, Tuple
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

def vectorize_pyaedt_api(json_path: str = "./pyaedt_api_examples mcp/examples.json", store_path: str = "./pyaedt_api_examples mcp/vec_base2", embed_model: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
    """
    Vectorize text entries from a JSON file containing PyAEDT API documentation and save embeddings.

    This function reads a JSON file with key-value pairs (function names and their references),
    generates embeddings for each entry using the specified SentenceTransformer model, and saves
    the embeddings, keys, values, and metadata to a specified directory. The JSON file is expected
    to have a dictionary structure where keys are function names and values are reference descriptions.
    This function should be run once to create a reusable knowledge base for querying.

    Args:
        json_path (str): Path to the JSON file containing PyAEDT API documentation.
        store_path (str): Directory path to save embeddings ('embeddings.npy'), keys ('keys.jsonl'),
            values ('values.jsonl'), and metadata ('meta.json').
        embed_model (str, optional): Name of the SentenceTransformer model to use for embedding.
            Defaults to 'sentence-transformers/all-MiniLM-L6-v2'.

    Returns:
        None: Saves the embeddings, keys, values, and metadata to the store_path and prints a confirmation.

    Raises:
        FileNotFoundError: If the JSON file does not exist.
        ValueError: If the JSON file is empty or contains invalid entries.
        RuntimeError: If embedding generation fails.

    Example:
        >>> vectorize_pyaedt_api(
        ...     json_path="api_info.json",
        ...     store_path="./pyaedt_kb",
        ...     embed_model="sentence-transformers/all-MiniLM-L6-v2"
        ... )
        Knowledge base saved to ./pyaedt_kb: 100 entries, embedding dim=384
    """
    # Validate JSON file
    json_path = os.path.expanduser(json_path)
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"JSON file not found: {json_path}")

    # Read JSON data
    with open(json_path, "r", encoding="utf-8") as f:
        api_data = json.load(f)
    
    if not api_data or not isinstance(api_data, dict):
        raise ValueError("JSON must contain a non-empty dictionary of API entries")

    # Prepare documents
    docs = [f"{k} {v}".strip() for k, v in api_data.items() if str(k).strip() and str(v).strip()]
    keys = [k for k, v in api_data.items() if str(k).strip() and str(v).strip()]
    values = [v for k, v in api_data.items() if str(k).strip() and str(v).strip()]
    
    if not docs:
        raise ValueError("No valid entries found in JSON file")

    # Generate embeddings
    try:
        model = SentenceTransformer(embed_model)
        embeddings = model.encode(docs, convert_to_numpy=True)
    except Exception as e:
        raise RuntimeError(f"Failed to generate embeddings with model {embed_model}: {str(e)}")

    # Save to store
    store_path = os.path.expanduser(store_path)
    os.makedirs(store_path, exist_ok=True)
    np.save(os.path.join(store_path, "embeddings.npy"), embeddings)
    with open(os.path.join(store_path, "keys.jsonl"), "w", encoding="utf-8") as f:
        for k in keys:
            f.write(json.dumps({"key": k}, ensure_ascii=False) + "\n")
    with open(os.path.join(store_path, "values.jsonl"), "w", encoding="utf-8") as f:
        for v in values:
            f.write(json.dumps({"value": v}, ensure_ascii=False) + "\n")
    metadata = {
        "created_at": int(time.time()),
        "embed_model": embed_model,
        "num_entries": len(docs),
        "dim": int(embeddings.shape[1])
    }
    with open(os.path.join(store_path, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    print(f"Knowledge base saved to {store_path}: {len(docs)} entries, embedding dim={embeddings.shape[1]}")



vectorize_pyaedt_api()