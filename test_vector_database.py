
import numpy as np

from vector_database import (
    get_vector_client,
    COLLECTION_NAME
)

from embedding_generator import load_embedding_model

from vector_search import vector_search


def test_vector_database():

    client = get_vector_client()

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )

    count = collection.count()

    # Verify collection is not empty
    assert count > 0

    # Verify unique chunk IDs
    stored_ids = collection.get(
        include=[]
    )["ids"]

    assert len(stored_ids) == count

    assert len(stored_ids) == len(set(stored_ids))

    # Verify stored embedding
    sample = collection.get(
        limit=1,
        include=["embeddings", "metadatas"]
    )

    embedding = sample["embeddings"][0]

    assert len(embedding) == 384

    assert np.isfinite(embedding).all()

    assert np.isclose(
        np.linalg.norm(embedding),
        1.0,
        atol=1e-5
    )

    # Load the model
    model = load_embedding_model()

    # Test vector retrieval
    results = vector_search(
        "AI tools for cybersecurity investigations",
        model,
        collection,
        top_k=3
    )

    # Verify result count
    assert len(results) == min(3, count)

    # Verify ranking
    scores = [
        result["similarity_score"]
        for result in results
    ]

    assert all(
        a >= b - 1e-6
        for a, b in zip(scores, scores[1:])
    )

    # Verify similarity range
    assert all(
        -1.0 - 1e-6 <= score <= 1.0 + 1e-6
        for score in scores
    )

    # Verify metadata preservation
    assert all(
        result["title"] and result["link"]
        for result in results
    )

    print("\nStored vectors:", count)

    print("Embedding dimensions:", len(embedding))

    print("Unique IDs verified.")

    print("Vector normalization verified.")

    print("Search ranking verified.")

    print("Similarity score range verified.")

    print("Metadata preservation verified.")

    print("\nTop retrieved results:")

    for result in results:

        print(
            round(result["similarity_score"], 4),
            result["title"]
        )

    print("\nVector database test passed.")


if __name__ == "__main__":

    test_vector_database()
