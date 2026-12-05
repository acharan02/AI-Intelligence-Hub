

from datetime import datetime, timezone, timedelta

from search_filters import build_metadata_filter

from vector_database import (
    get_vector_client,
    COLLECTION_NAME
)

from embedding_generator import load_embedding_model

from vector_search import vector_search


def test_search_filters():

    # Test filter construction
    assert build_metadata_filter() is None

    assert build_metadata_filter(
        source="OpenAI"
    ) == {
        "source": {"$eq": "OpenAI"}
    }

    print("Filter construction verified.")

    client = get_vector_client()

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )

    model = load_embedding_model()

    # Verify source filtering
    results = vector_search(
        "Artificial intelligence",
        model,
        collection,
        source="OpenAI"
    )

    assert results

    assert all(
        result["source"] == "OpenAI"
        for result in results
    )

    print("Source filtering passed.")

    # Verify document type filtering
    results = vector_search(
        "Machine learning",
        model,
        collection,
        document_type="research"
    )

    assert results

    assert all(
        result["type"] == "research"
        for result in results
    )

    print("Document type filtering passed.")

    # Verify combined filtering
    now = datetime.now(timezone.utc)

    cutoff = now - timedelta(days=30)

    results = vector_search(
        "Cybersecurity automation",
        model,
        collection,
        source="OpenAI",
        document_type="news",
        days=30
    )

    for result in results:

        assert result["source"] == "OpenAI"

        assert result["type"] == "news"

        timestamp = result["published_timestamp"]

        assert timestamp != -1

        assert int(cutoff.timestamp()) <= timestamp

        assert timestamp <= int(
            datetime.now(timezone.utc).timestamp()
        )

    if results:

        print("Date and combined filtering passed.")

    else:

        print(
            "Date filtering inconclusive: "
            "no matching recent documents."
        )

    # Verify no matching records
    results = vector_search(
        "Artificial intelligence",
        model,
        collection,
        source="Nonexistent Source"
    )

    assert results == []

    print("Empty result handling passed.")

    # Verify invalid input
    try:

        build_metadata_filter(days=-5)

    except ValueError:

        print("Invalid date filter validation passed.")

    else:

        raise AssertionError(
            "Invalid date filter was accepted."
        )

    print("\nSearch filter tests completed.")


if __name__ == "__main__":

    test_search_filters()
