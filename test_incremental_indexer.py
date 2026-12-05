
import chromadb
import numpy as np

from uuid import uuid4

from incremental_indexer import synchronize_chunks


def create_chunk(chunk_id, text):

    return {
        "chunk_id": chunk_id,
        "document_id": f"document_{chunk_id}",
        "chunk_index": 0,
        "text": text,
        "title": "Test document",
        "word_count": len(text.split()),
        "source": "Test Source",
        "type": "news",
        "link": f"https://example.com/{chunk_id}",
        "published_utc": "2026-12-05T00:00:00+00:00",
        "summary_origin": "rss_summary"
    }


def test_incremental_indexer():

    # Use an isolated in-memory test database
    client = chromadb.EphemeralClient()

    collection_name = (
        f"incremental_test_{uuid4().hex}"
    )

    collection = client.create_collection(
        name=collection_name,
        embedding_function=None,
        configuration={
            "hnsw": {"space": "cosine"}
        }
    )

    embedding_calls = []

    # Simulate embedding generation
    def fake_embed(chunks):

        embedding_calls.extend(
            chunk["chunk_id"]
            for chunk in chunks
        )

        vectors = np.zeros(
            (len(chunks), 384),
            dtype=np.float32
        )

        vectors[:, 0] = 1.0

        return vectors

    try:

        # Initial dataset
        a = create_chunk("A", "Original AI content")
        b = create_chunk("B", "Machine learning news")
        c = create_chunk("C", "Deep learning research")
        d = create_chunk("D", "Obsolete information")

        initial_chunks = [a, b, c, d]

        first = synchronize_chunks(
            collection,
            initial_chunks,
            fake_embed
        )

        assert first["new"] == 4
        assert first["total_vectors"] == 4

        # Verify unchanged dataset
        embedding_calls.clear()

        second = synchronize_chunks(
            collection,
            initial_chunks,
            fake_embed
        )

        assert second["unchanged"] == 4
        assert second["embeddings_generated"] == 0
        assert embedding_calls == []

        # Modify chunk A
        modified_a = a.copy()

        modified_a["text"] = "Updated AI content"

        modified_a["word_count"] = len(
            modified_a["text"].split()
        )

        # Change only metadata for chunk B
        updated_b = b.copy()

        updated_b["source"] = "Updated Source"

        # Add new chunk E
        e = create_chunk("E", "New AI research")

        # Keep C unchanged and remove D
        updated_chunks = [
            modified_a,
            updated_b,
            c,
            e
        ]

        third = synchronize_chunks(
            collection,
            updated_chunks,
            fake_embed
        )

        assert third["new"] == 1
        assert third["modified"] == 1
        assert third["metadata_updates"] == 1
        assert third["unchanged"] == 1
        assert third["obsolete"] == 1

        assert third["embeddings_generated"] == 2

        assert set(embedding_calls) == {"A", "E"}

        assert third["total_vectors"] == 4

        # Verify stored IDs
        stored = collection.get(
            include=["documents", "metadatas"]
        )

        assert set(stored["ids"]) == {
            "A", "B", "C", "E"
        }

        records = dict(zip(
            stored["ids"],
            zip(
                stored["documents"],
                stored["metadatas"]
            )
        ))

        assert records["A"][0] == "Updated AI content"

        assert (
            records["B"][1]["source"]
            == "Updated Source"
        )

        print("\nAll incremental indexing tests passed.")

    finally:

        client.delete_collection(
            name=collection_name
        )


if __name__ == "__main__":

    test_incremental_indexer()
