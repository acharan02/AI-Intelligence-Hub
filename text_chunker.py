
import hashlib

from database import get_documents


# Chunking configuration
CHUNK_SIZE = 100
CHUNK_OVERLAP = 20


# Split text into overlapping chunks
def split_text(
    text,
    chunk_size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):

    # Validate configuration
    if type(chunk_size) is not int or chunk_size <= 0:
        raise ValueError(
            "Chunk size must be a positive integer."
        )

    if type(overlap) is not int or not 0 <= overlap < chunk_size:
        raise ValueError(
            "Overlap must be between 0 and chunk size - 1."
        )

    # Handle missing or empty text
    if not isinstance(text, str) or not text.strip():
        return []

    words = text.split()

    chunks = []

    step_size = chunk_size - overlap

    for start in range(0, len(words), step_size):

        end = start + chunk_size

        chunk_words = words[start:end]

        chunk = " ".join(chunk_words)

        chunks.append(chunk)

        # Stop after including the final word
        if end >= len(words):
            break

    return chunks


# Generate a unique chunk identifier
def generate_chunk_id(document_id, chunk_index):

    unique_string = f"{document_id}|{chunk_index}"

    return hashlib.sha256(
        unique_string.encode("utf-8")
    ).hexdigest()


# Convert a document into structured chunks
def chunk_document(document):

    text = document["summary"]

    text_chunks = split_text(text)

    chunks = []

    for index, text_chunk in enumerate(text_chunks):

        chunk_data = {
            "chunk_id": generate_chunk_id(
                document["id"],
                index
            ),
            "document_id": document["id"],
            "chunk_index": index,
            "text": text_chunk,
            "word_count": len(text_chunk.split()),
            "title": document["title"],
            "source": document["source"],
            "type": document["type"],
            "link": document["link"],
            "published_utc": document["published_utc"],
            "summary_origin": document["summary_origin"]
        }

        chunks.append(chunk_data)

    return chunks


# Process the complete document collection
def build_chunks(documents):

    all_chunks = []

    for document in documents:

        document_chunks = chunk_document(document)

        all_chunks.extend(document_chunks)

    print("Documents processed:", len(documents))

    print("Total chunks generated:", len(all_chunks))

    return all_chunks


# Main execution block
if __name__ == "__main__":

    documents = get_documents(limit=None)

    chunks = build_chunks(documents)

    if chunks:

        print("\nSample chunk:")

        for key, value in chunks[0].items():

            print(f"{key}: {value}")
