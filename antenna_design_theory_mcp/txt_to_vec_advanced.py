import os
import json
import uuid
import time
from pathlib import Path
from typing import List, Tuple
import numpy as np
from fastembed import TextEmbedding
import spacy
from tqdm import tqdm
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Predefined parameters
INPUT_PATH = "./antenna_design_theory_mcp/antenna_design_theory_all.txt"  # Path to input .txt file
STORE_PATH = "./hfss_kb_fast"  # Path to store embeddings and metadata
MAX_CHARS = 2000  # Maximum characters per chunk
OVERLAP = 300  # Overlap characters between chunks
EMBED_MODEL = "BAAI/bge-small-en-v1.5"  # Embedding model name
BATCH_CHAR_LIMIT = 500000  # Max characters per batch for spaCy processing
EMBED_BATCH_SIZE = 32  # Batch size for embedding to reduce memory usage

def read_text(file_path: Path) -> str:
    """Read and clean text from a file, normalizing newlines and spaces."""
    logger.info(f"Reading file: {file_path}")
    try:
        with open(file_path, 'r', encoding="utf-8", errors="ignore") as f:
            text = "".join(tqdm(f, desc="Reading input file", unit="lines"))
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = " ".join(text.split())
        return text.strip()
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {e}")
        raise

def split_chunks(text: str, max_chars: int = 2000, overlap: int = 300, batch_char_limit: int = 500000) -> List[Tuple[str, int, int]]:
    """
    Split text into semantic chunks using recursive chunking with paragraph and sentence boundaries.
    Processes paragraphs in batches to stay within spaCy's max_length limit, with fallback to character-based splitting.
    """
    logger.info("Loading spaCy model for sentence splitting")
    try:
        if not spacy.util.is_package("en_core_web_sm"):
            raise OSError(
                "spaCy model 'en_core_web_sm' is not installed. "
                "Please install it using: python -m spacy download en_core_web_sm"
            )
        nlp = spacy.load("en_core_web_sm", disable=["ner", "lemmatizer"])
        nlp.max_length = batch_char_limit
    except Exception as e:
        logger.error(f"Failed to load spaCy model: {e}")
        raise
    
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    split_paragraphs = []
    for para in paragraphs:
        if len(para) > batch_char_limit:
            start = 0
            while start < len(para):
                end = min(start + batch_char_limit, len(para))
                split_paragraphs.append(para[start:end])
                start += batch_char_limit
        else:
            split_paragraphs.append(para)
    
    batch, batch_size = [], 0
    batches = []
    position = 0
    for para in split_paragraphs:
        para_size = len(para) + 2
        if batch_size + para_size <= batch_char_limit:
            batch.append((para, position))
            batch_size += para_size
        else:
            batches.append(batch)
            batch, batch_size = [(para, position)], para_size
        position += para_size
    if batch:
        batches.append(batch)
    
    chunks, current_chunk, current_start = [], "", 0
    
    for batch_idx, batch in enumerate(tqdm(batches, desc="Processing paragraph batches", unit="batches")):
        batch_text = "\n\n".join([para for para, _ in batch])
        try:
            batch_doc = nlp(batch_text) if batch_text else None
            batch_sentences = [sent.text.strip() for sent in batch_doc.sents if sent.text.strip()] if batch_doc else []
        except Exception as e:
            logger.warning(f"spaCy failed on batch {batch_idx}: {e}. Falling back to character-based splitting.")
            batch_sentences = []
        
        current_batch_pos = batch[0][1] if batch else position
        batch_chunk, batch_chunk_start = "", current_batch_pos
        
        for para, para_pos in batch:
            if not current_chunk:
                current_start = para_pos
            
            if len(current_chunk) + len(para) + 2 <= max_chars:
                current_chunk = (current_chunk + "\n\n" + para) if current_chunk else para
            else:
                if current_chunk:
                    chunks.append((current_chunk, current_start, current_start + len(current_chunk)))
                    carry = current_chunk[-overlap:] if overlap and len(current_chunk) > overlap else ""
                    current_chunk = (carry + "\n\n" + para).strip() if carry else para
                    current_start = (current_start + len(current_chunk) - len(para)) if carry else para_pos
                else:
                    if batch_sentences and any(para in s for s in batch_sentences):
                        para_sentences = [s for s in batch_sentences if para in s]
                        batch_sentences = [s for s in batch_sentences if s not in para_sentences]
                        sent_chunk, sent_start = "", para_pos
                        
                        for sent in para_sentences:
                            if len(sent_chunk) + len(sent) + 1 <= max_chars:
                                sent_chunk = (sent_chunk + " " + sent).strip() if sent_chunk else sent
                            else:
                                if sent_chunk:
                                    chunks.append((sent_chunk, sent_start, sent_start + len(sent_chunk)))
                                    carry = sent_chunk[-overlap:] if overlap and len(sent_chunk) > overlap else ""
                                    sent_chunk = (carry + " " + sent).strip() if carry else sent
                                    sent_start += len(sent_chunk) - len(sent) if carry else len(sent) + 1
                                else:
                                    start = 0
                                    while start < len(para):
                                        end = min(start + max_chars, len(para))
                                        chunks.append((para[start:end], para_pos + start, para_pos + end))
                                        start += max_chars - overlap if overlap else max_chars
                        if sent_chunk:
                            chunks.append((sent_chunk, sent_start, sent_start + len(sent_chunk)))
                    else:
                        start = 0
                        while start < len(para):
                            end = min(start + max_chars, len(para))
                            chunks.append((para[start:end], para_pos + start, para_pos + end))
                            start += max_chars - overlap if overlap else max_chars
        
        if current_chunk:
            chunks.append((current_chunk, current_start, current_start + len(current_chunk)))
            current_chunk, current_start = "", position
    
    logger.info(f"Created {len(chunks)} chunks")
    return chunks

def embed_texts(texts: List[str], model_name: str = "BAAI/bge-small-en-v1.5", batch_size: int = 32) -> np.ndarray:
    """Generate normalized embeddings for a list of texts using fastembed, processing in smaller batches."""
    logger.info(f"Generating embeddings for {len(texts)} texts in batches of {batch_size}")
    try:
        embedding_model = TextEmbedding(model_name=model_name)
        embeddings = []
        for i in tqdm(range(0, len(texts), batch_size), desc="Processing embedding batches", unit="batches"):
            batch_texts = texts[i:i + batch_size]
            try:
                batch_embeddings = np.vstack([emb for emb in embedding_model.embed(batch_texts, batch_size=batch_size)]).astype("float32")
                embeddings.append(batch_embeddings)
            except Exception as e:
                logger.warning(f"Embedding failed for batch {i//batch_size}: {e}. Retrying with smaller batch size.")
                # Retry with half the batch size
                smaller_batch_size = max(1, batch_size // 2)
                batch_embeddings = np.vstack([emb for emb in embedding_model.embed(batch_texts, batch_size=smaller_batch_size)]).astype("float32")
                embeddings.append(batch_embeddings)
        embeddings = np.vstack(embeddings)
        embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-12
        return embeddings
    except Exception as e:
        logger.error(f"Error generating embeddings: {e}")
        raise

def save_store(store_path: Path, embeddings: np.ndarray, chunks: List[dict], metadata: dict):
    """Save embeddings, chunks, and metadata to the specified store directory."""
    store_path.mkdir(parents=True, exist_ok=True)
    logger.info(f"Saving knowledge base to {store_path}")
    
    with tqdm(total=1, desc="Saving embeddings") as pbar:
        np.save(store_path / "embeddings.npy", embeddings)
        pbar.update(1)
    
    with (store_path / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for chunk in tqdm(chunks, desc="Saving chunks", unit="chunks"):
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    
    with tqdm(total=1, desc="Saving metadata") as pbar:
        (store_path / "meta.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        pbar.update(1)

def ingest_file(input_path: str, store_path: str, max_chars: int, overlap: int, embed_model: str, embed_batch_size: int = 32):
    """Process a text file, chunk it semantically, vectorize, and store the knowledge base."""
    input_path = Path(input_path).expanduser().resolve()
    if not input_path.exists():
        logger.error(f"Input file not found: {input_path}")
        raise FileNotFoundError(f"Input file not found: {input_path}")
    
    logger.info(f"Starting processing of {input_path}")
    
    text = read_text(input_path)
    
    logger.info(f"Splitting text into chunks (max_chars={max_chars}, overlap={overlap})")
    chunks = split_chunks(text, max_chars=max_chars, overlap=overlap, batch_char_limit=BATCH_CHAR_LIMIT)
    chunk_data = [
        {"id": str(uuid.uuid4()), "source": input_path.name, "start": start, "end": end, "text": chunk}
        for chunk, start, end in chunks
    ]
    
    embeddings = embed_texts([chunk["text"] for chunk in chunk_data], model_name=embed_model, batch_size=embed_batch_size)
    
    metadata = {
        "created_at": int(time.time()),
        "embed_mode": "local",
        "embed_model": embed_model,
        "num_chunks": len(chunks),
        "dim": int(embeddings.shape[1])
    }
    
    save_store(Path(store_path), embeddings, chunk_data, metadata)
    logger.info(f"Knowledge base saved to {store_path}: {len(chunks)} chunks, embedding dim={embeddings.shape[1]}")

if __name__ == "__main__":
    try:
        ingest_file(INPUT_PATH, STORE_PATH, MAX_CHARS, OVERLAP, EMBED_MODEL, EMBED_BATCH_SIZE)
    except Exception as e:
        logger.error(f"Script PillarScript execution failed: {e}")
        raise