
from time import perf_counter

from vector_database import (
    get_vector_client,
    COLLECTION_NAME
)
from embedding_generator import load_embedding_model
from vector_search import vector_search


def evaluate_retrieval():

    client = get_vector_client()

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )

    model = load_embedding_model()

    test_cases = [
        (
            "AI tools for cybersecurity investigations",
            "NightFalcon"
        ),
        (
            "Intuit and OpenAI build NightFalcon",
            "NightFalcon"
        )
    ]

    hits = 0
    reciprocal_ranks = []

    for query, expected in test_cases:

        start = perf_counter()

        results = vector_search(
            query, model, collection, top_k=5
        )

        elapsed = perf_counter() - start

        rank = next(
            (
                i for i, result in enumerate(results, 1)
                if expected.lower() in result["title"].lower()
            ),
            None
        )

        if rank is not None:
            hits += 1

        reciprocal_ranks.append(
            1 / rank if rank else 0
        )

        print("\nQuery:", query)
        print("Expected result:", expected)
        print("Retrieved rank:", rank)
        print(f"Latency: {elapsed:.3f} seconds")

    print("\nEvaluation summary")

    print("Hit Rate@5:", hits / len(test_cases))

    print(
        "MRR@5:",
        sum(reciprocal_ranks) / len(test_cases)
    )


if __name__ == "__main__":
    evaluate_retrieval()
