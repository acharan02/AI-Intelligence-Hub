
from semantic_search import (
    initialize_search_engine,
    semantic_search
)


def test_semantic_search():

    model, chunks, embeddings = (
        initialize_search_engine()
    )

    query = (
        "AI tools for cybersecurity investigations"
    )

    results = semantic_search(
        query,
        model,
        chunks,
        embeddings,
        top_k=3
    )

    # Verify result count
    assert len(results) == min(3, len(chunks))

    # Extract similarity scores
    scores = [
        result["similarity_score"]
        for result in results
    ]

    # Verify descending ranking
    assert scores == sorted(
        scores,
        reverse=True
    )

    # Verify valid similarity range
    assert all(
        -1.0 <= score <= 1.0
        for score in scores
    )

    # Verify unique result chunk IDs
    chunk_ids = [
        result["chunk_id"]
        for result in results
    ]

    assert len(chunk_ids) == len(set(chunk_ids))

    # Verify source metadata
    assert all(
        result["title"] and result["link"]
        for result in results
    )

    print("\nSemantic search test passed.")

    for result in results:

        print(
            round(result["similarity_score"], 4),
            result["title"]
        )


if __name__ == "__main__":

    test_semantic_search()
