
import numpy as np

from sentence_transformers import SentenceTransformer

from database import get_documents
from text_chunker import build_chunks


# Model configuration
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 8


# Load the pretrained model
def load_embedding_model():

    print("Loading embedding model...")

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    print("Embedding model loaded successfully.")

    return model


# Inspect model-specific tokenization
def inspect_tokenization(model, text):

    tokens = model.tokenizer.tokenize(text)

    token_ids = model.tokenizer(
        text,
        add_special_tokens=True,
        truncation=False
    )["input_ids"]

    print("Original text:", text)
    print("Word count:", len(text.split()))
    print("Tokens:", tokens)
    print("Token IDs:", token_ids)
    print("Total tokens:", len(token_ids))


# Combine title and chunk content
def prepare_embedding_text(chunk):

    title = chunk["title"]

    text = chunk["text"]

    return f"{title}\n{text}"


# Validate model input limits
def validate_token_lengths(model, texts):

    token_lengths = []

    for text in texts:

        token_ids = model.tokenizer(
            text,
            add_special_tokens=True,
            truncation=False,
            verbose=False
        )["input_ids"]

        token_lengths.append(len(token_ids))

    maximum_tokens = max(token_lengths, default=0)

    model_limit = model.max_seq_length

    print("Model token limit:", model_limit)
    print("Maximum input tokens:", maximum_tokens)

    if maximum_tokens > model_limit:

        raise ValueError(
            "Some chunks exceed the model token limit."
        )

    return token_lengths


# Generate embeddings for all chunks
def generate_embeddings(model, chunks):

    if not chunks:

        raise ValueError("No chunks available.")

    texts = [
        prepare_embedding_text(chunk)
        for chunk in chunks
    ]

    validate_token_lengths(model, texts)

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings


# Main execution block
if __name__ == "__main__":

    # Retrieve documents from SQLite
    documents = get_documents(limit=None)

    # Generate text chunks
    chunks = build_chunks(documents)

    # Load embedding model
    model = load_embedding_model()

    # Generate embeddings
    embeddings = generate_embeddings(model, chunks)

    # Display embedding information
    print("\nEmbedding generation completed.")

    print("Embedding matrix shape:", embeddings.shape)

    print("Total embeddings:", len(embeddings))

    print("Embedding dimensions:", embeddings.shape[1])

    print("Data type:", embeddings.dtype)

    print("First 10 values:", embeddings[0][:10])

    print("Vector magnitude:", np.linalg.norm(embeddings[0]))

    print("Memory usage:", embeddings.nbytes, "bytes")

    # Validate results
    assert embeddings.shape == (len(chunks), 384)

    assert np.isfinite(embeddings).all()

    assert np.allclose(
        np.linalg.norm(embeddings, axis=1),
        1.0,
        atol=1e-5
    )

    print("Embedding validation passed.")
