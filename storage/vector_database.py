import hashlib
import os

from embedding_generator import prepare_embedding_text
import chromadb
import numpy as np

from pathlib import Path
from datetime import datetime

from database import get_documents
from text_chunker import build_chunks

from embedding_generator import (
    MODEL_NAME,
    load_embedding_model,
    generate_embeddings
)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent

CHROMA_PATH = Path(
    os.getenv(
        "CHROMA_PATH",
        str(PROJECT_DIR / "chroma_db")
    )
)

COLLECTION_NAME = "ai_intelligence_minilm_v1"

INSERT_BATCH_SIZE = 100

EMBEDDING_DIMENSIONS = 384


# ==========================================
# CREATE PERSISTENT DATABASE CLIENT
# ==========================================

def get_vector_client():

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    return client


# ==========================================
# CREATE OR RETRIEVE COLLECTION
# ==========================================

def get_or_create_vector_collection(client):

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,

        embedding_function=None,

        configuration={
            "hnsw": {
                "space": "cosine"
            }
        },

        metadata={
            "embedding_model": MODEL_NAME,
            "embedding_dimensions": EMBEDDING_DIMENSIONS,
            "index_version": 1
        }
    )

    return collection

def convert_to_timestamp(date_string):

    if not date_string:
        return -1

    try:

        date_object = datetime.fromisoformat(
            date_string
        )

        if date_object.tzinfo is None:
            return -1

        return int(date_object.timestamp())

    except (ValueError, TypeError, OverflowError, OSError):

        return -1

def generate_content_hash(chunk):

    text = prepare_embedding_text(chunk)

    hash_input = f"{MODEL_NAME}|normalized-v1|{text}"

    return hashlib.sha256(
        hash_input.encode("utf-8")
    ).hexdigest()

# ==========================================
# PREPARE CHUNK METADATA
# ==========================================

def prepare_metadata(chunk):

    return {
        "document_id": chunk["document_id"],
        "chunk_index": chunk["chunk_index"],
        "title": chunk["title"],
        "source": chunk["source"],
        "type": chunk["type"],
        "link": chunk["link"],

        "published_utc": chunk["published_utc"] or "",

        "published_timestamp": convert_to_timestamp(
            chunk["published_utc"]
        ),

        "summary_origin": chunk["summary_origin"],
        "word_count": chunk["word_count"],

        "content_hash": generate_content_hash(chunk)
    }
# ==========================================
# INSERT OR UPDATE EMBEDDINGS
# ==========================================

def upsert_embeddings(collection, chunks, embeddings):

    # Validate chunks
    if not chunks:

        raise ValueError(
            "No chunks available."
        )

    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )

    # Validate embedding shape
    if embeddings.shape != (
        len(chunks),
        EMBEDDING_DIMENSIONS
    ):

        raise ValueError(
            f"Invalid embedding shape: {embeddings.shape}"
        )

    # Validate numerical values
    if not np.isfinite(embeddings).all():

        raise ValueError(
            "Embeddings contain invalid numerical values."
        )

    # Validate vector normalization
    if not np.allclose(
        np.linalg.norm(embeddings, axis=1),
        1.0,
        atol=1e-5
    ):

        raise ValueError(
            "Embeddings must be normalized."
        )

    # Extract chunk IDs
    ids = [
        chunk["chunk_id"]
        for chunk in chunks
    ]

    # Validate unique IDs
    if len(ids) != len(set(ids)):

        raise ValueError(
            "Duplicate chunk IDs detected."
        )

    # Extract document content
    documents = [
        chunk["text"]
        for chunk in chunks
    ]

    # Prepare metadata
    metadatas = [
        prepare_metadata(chunk)
        for chunk in chunks
    ]

    # Count existing vectors
    before_count = collection.count()

    print("\nExisting vectors:", before_count)

    print("Storing embeddings in ChromaDB...")

    # Insert or update records in batches
    for start in range(
        0,
        len(chunks),
        INSERT_BATCH_SIZE
    ):

        end = start + INSERT_BATCH_SIZE

        collection.upsert(
            ids=ids[start:end],

            documents=documents[start:end],

            embeddings=embeddings[start:end].tolist(),

            metadatas=metadatas[start:end]
        )

    # Count vectors after insertion
    after_count = collection.count()

    new_records = after_count - before_count

    existing_records = len(chunks) - new_records

    print("\nVector storage summary")

    print("-" * 50)

    print("Chunks processed:", len(chunks))

    print("New vector records:", new_records)

    print("Existing records updated:", existing_records)

    print("Total stored vectors:", after_count)


# ==========================================
# KNOWLEDGE BASE INDEXING PIPELINE
# ==========================================

def index_knowledge_base():

    print("=" * 60)

    print("AI INTELLIGENCE HUB - VECTOR INDEXING")

    print("=" * 60)

    # Retrieve documents from SQLite
    documents = get_documents(limit=None)

    if not documents:

        raise ValueError(
            "Knowledge base is empty."
        )

    # Generate text chunks
    chunks = build_chunks(documents)

    if not chunks:

        raise ValueError(
            "No text chunks generated."
        )

    # Load embedding model
    model = load_embedding_model()

    # Generate document embeddings
    embeddings = generate_embeddings(
        model,
        chunks
    )

    print("Embedding matrix shape:", embeddings.shape)

    # Initialize persistent vector database
    client = get_vector_client()

    # Create or retrieve collection
    collection = get_or_create_vector_collection(client)

    print("\nCollection:", collection.name)

    print("Database path:", CHROMA_PATH)

    # Store embeddings
    upsert_embeddings(
        collection,
        chunks,
        embeddings
    )

    print("\n" + "=" * 60)

    print("VECTOR INDEXING COMPLETED SUCCESSFULLY")

    print("=" * 60)


# ==========================================
# MAIN EXECUTION BLOCK
# ==========================================

if __name__ == "__main__":

    index_knowledge_base()
