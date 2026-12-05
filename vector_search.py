
from vector_database import (
    get_vector_client,
    COLLECTION_NAME
)

from embedding_generator import (
    load_embedding_model,
    validate_token_lengths
)

from semantic_search import display_results

from search_filters import build_metadata_filter


TOP_K = 5


# ==========================================
# FILTERED SEMANTIC VECTOR SEARCH
# ==========================================

def vector_search(
    query,
    model,
    collection,
    top_k=TOP_K,
    source=None,
    document_type=None,
    days=None
):

    # Validate query
    if not isinstance(query, str) or not query.strip():

        raise ValueError(
            "Search query cannot be empty."
        )

    # Validate Top K
    if type(top_k) is not int or top_k <= 0:

        raise ValueError(
            "Top K must be a positive integer."
        )

    count = collection.count()

    if count == 0:

        raise ValueError(
            "Vector collection is empty."
        )

    # Build metadata filter
    where_filter = build_metadata_filter(
        source=source,
        document_type=document_type,
        days=days
    )

    # Identify eligible records
    if where_filter is not None:

        matching_records = collection.get(
            where=where_filter,
            include=[]
        )

        eligible_count = len(
            matching_records["ids"]
        )

    else:

        eligible_count = count

    print("Eligible chunks:", eligible_count)

    # Handle filters with no matching records
    if eligible_count == 0:

        return []

    # Prepare query
    query = query.strip()

    validate_token_lengths(model, [query])

    # Generate query embedding
    query_embedding = model.encode(
        query,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Search vector database
    response = collection.query(
        query_embeddings=[
            query_embedding.tolist()
        ],

        n_results=min(
            top_k,
            eligible_count
        ),

        where=where_filter,

        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    # Process search results
    results = []

    for index, chunk_id in enumerate(
        response["ids"][0]
    ):

        metadata = response["metadatas"][0][index]

        distance = response["distances"][0][index]

        result = metadata.copy()

        result["chunk_id"] = chunk_id

        result["text"] = (
            response["documents"][0][index]
        )

        result["distance"] = float(distance)

        result["similarity_score"] = float(
            1 - distance
        )

        results.append(result)

    return results


# ==========================================
# INTERACTIVE SEARCH INTERFACE
# ==========================================

def run_vector_search_interface():

    print("=" * 60)

    print("AI INTELLIGENCE HUB - FILTERED SEARCH")

    print("=" * 60)

    client = get_vector_client()

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )

    print("Stored vectors:", collection.count())

    model = load_embedding_model()

    print("\nSearch engine initialized.")

    print("Type 'exit' or 'quit' to close.")

    while True:

        query = input(
            "\nEnter your search query: "
        ).strip()

        if query.lower() in ("exit", "quit"):

            print("Closing search engine.")

            break

        if not query:

            print("Please enter a valid query.")

            continue

        try:

            source = input(
                "Source (OpenAI/Google AI/Hugging Face/arXiv): "
            ).strip() or None

            document_type = input(
                "Document type (news/research): "
            ).strip().lower() or None

            days_input = input(
                "Published within how many days? "
            ).strip()

            days = int(days_input) if days_input else None

            top_k_input = input(
                "Number of results (default 5): "
            ).strip()

            top_k = (
                int(top_k_input)
                if top_k_input
                else TOP_K
            )

            results = vector_search(
                query,
                model,
                collection,
                top_k=top_k,
                source=source,
                document_type=document_type,
                days=days
            )

            if not results:

                print(
                    "\nNo documents match the selected filters."
                )

                continue

            display_results(results)

        except (ValueError, OverflowError) as error:

            print("Search error:", error)


if __name__ == "__main__":

    run_vector_search_interface()
