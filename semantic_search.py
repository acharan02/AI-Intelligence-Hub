
import numpy as np

from database import get_documents
from text_chunker import build_chunks

from embedding_generator import (
    load_embedding_model,
    generate_embeddings,
    validate_token_lengths
)

from similarity import calculate_similarity_scores


TOP_K = 5


# Initialize the semantic search engine
def initialize_search_engine():

    documents = get_documents(limit=None)

    if not documents:
        raise ValueError(
            "No documents available in the database."
        )

    chunks = build_chunks(documents)

    model = load_embedding_model()

    embeddings = generate_embeddings(model, chunks)

    print("\nSemantic search engine initialized.")

    return model, chunks, embeddings


# Perform semantic retrieval
def semantic_search(
    query,
    model,
    chunks,
    embeddings,
    top_k=TOP_K
):

    # Validate input
    if not isinstance(query, str) or not query.strip():

        raise ValueError(
            "Search query cannot be empty."
        )

    if type(top_k) is not int or top_k <= 0:

        raise ValueError(
            "Top K must be a positive integer."
        )

    if len(chunks) != len(embeddings):

        raise ValueError(
            "Chunks and embeddings do not match."
        )

    # Generate query embedding
    query = query.strip()

    validate_token_lengths(model, [query])

    query_embedding = model.encode(
        query,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Calculate similarity scores
    scores = calculate_similarity_scores(
        query_embedding,
        embeddings
    )

    # Rank results
    ranked_indices = np.argsort(
        -scores,
        kind="stable"
    )

    # Select Top-K results
    top_indices = ranked_indices[:top_k]

    results = []

    for index in top_indices:

        result = chunks[index].copy()

        result["similarity_score"] = float(
            scores[index]
        )

        results.append(result)

    return results


# Display search results
def display_results(results):

    print("\nSearch results:", len(results))

    for rank, result in enumerate(results, start=1):

        print(f"\nRank: {rank}")

        print(
            "Similarity:",
            round(result["similarity_score"], 4)
        )

        print("Title:", result["title"])
        print("Source:", result["source"])
        print("Type:", result["type"])
        print("Published:", result["published_utc"])
        print("Content:", result["text"])
        print("Link:", result["link"])

        print("-" * 80)


# Interactive search interface
def run_search_interface():

    model, chunks, embeddings = (
        initialize_search_engine()
    )

    while True:

        query = input(
            "\nEnter your search query: "
        ).strip()

        if query.lower() in ("exit", "quit"):

            print("Closing semantic search engine.")

            break

        if not query:

            print("Please enter a valid query.")

            continue

        try:

            results = semantic_search(
                query,
                model,
                chunks,
                embeddings
            )

            display_results(results)

        except ValueError as error:

            print("Search error:", error)


if __name__ == "__main__":

    run_search_interface()
