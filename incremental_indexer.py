
from database import get_documents

from text_chunker import build_chunks

from embedding_generator import (
    load_embedding_model,
    generate_embeddings
)

from vector_database import (
    get_vector_client,
    get_or_create_vector_collection,
    prepare_metadata,
    upsert_embeddings,
    INSERT_BATCH_SIZE
)


# Retrieve existing vector metadata
def get_existing_records(collection):

    records = collection.get(
        include=["metadatas"]
    )

    return dict(zip(
        records["ids"],
        records["metadatas"]
    ))


# Classify chunks based on changes
def classify_chunks(chunks, existing_records):

    new_chunks = []
    modified_chunks = []
    metadata_updates = []
    unchanged_chunks = []

    current_ids = set()

    for chunk in chunks:

        chunk_id = chunk["chunk_id"]

        if chunk_id in current_ids:
            raise ValueError(
                "Duplicate chunk ID detected."
            )

        current_ids.add(chunk_id)

        current_metadata = prepare_metadata(chunk)

        old_metadata = existing_records.get(chunk_id)

        if old_metadata is None:

            new_chunks.append(chunk)

        elif (
            old_metadata.get("content_hash")
            != current_metadata["content_hash"]
        ):

            modified_chunks.append(chunk)

        elif any(
            old_metadata.get(key) != value
            for key, value in current_metadata.items()
        ):

            metadata_updates.append(chunk)

        else:

            unchanged_chunks.append(chunk)

    obsolete_ids = sorted(
        set(existing_records) - current_ids
    )

    return {
        "new": new_chunks,
        "modified": modified_chunks,
        "metadata_updates": metadata_updates,
        "unchanged": unchanged_chunks,
        "obsolete": obsolete_ids
    }


# Update metadata without regenerating embeddings
def update_chunk_metadata(collection, chunks):

    for start in range(
        0, len(chunks), INSERT_BATCH_SIZE
    ):

        batch = chunks[
            start:start + INSERT_BATCH_SIZE
        ]

        collection.update(
            ids=[
                chunk["chunk_id"]
                for chunk in batch
            ],

            metadatas=[
                prepare_metadata(chunk)
                for chunk in batch
            ]
        )


# Delete obsolete vector records
def remove_obsolete_chunks(collection, obsolete_ids):

    for start in range(
        0, len(obsolete_ids), INSERT_BATCH_SIZE
    ):

        batch = obsolete_ids[
            start:start + INSERT_BATCH_SIZE
        ]

        collection.delete(ids=batch)


# Generate embeddings only when required
def embed_changed_chunks(chunks):

    model = load_embedding_model()

    return generate_embeddings(model, chunks)


# Synchronize the complete knowledge base
def synchronize_chunks(
    collection,
    chunks,
    embed_function=embed_changed_chunks
):

    # Prevent accidental deletion from empty input
    if not chunks:

        raise ValueError(
            "Cannot synchronize an empty chunk collection."
        )

    existing_records = get_existing_records(
        collection
    )

    changes = classify_chunks(
        chunks,
        existing_records
    )

    stats = {
        key: len(value)
        for key, value in changes.items()
    }

    print("\nChange detection summary")
    print("-" * 50)

    print("Existing vectors:", len(existing_records))
    print("Current chunks:", len(chunks))
    print("New chunks:", stats["new"])
    print("Modified chunks:", stats["modified"])
    print("Metadata-only updates:", stats["metadata_updates"])
    print("Unchanged chunks:", stats["unchanged"])
    print("Obsolete chunks:", stats["obsolete"])

    chunks_to_embed = (
        changes["new"] + changes["modified"]
    )

    stats["embeddings_generated"] = len(
        chunks_to_embed
    )

    # Generate and store new or modified embeddings
    if chunks_to_embed:

        embeddings = embed_function(
            chunks_to_embed
        )

        upsert_embeddings(
            collection,
            chunks_to_embed,
            embeddings
        )

    else:

        print("\nNo embedding generation required.")

    # Update changed metadata
    update_chunk_metadata(
        collection,
        changes["metadata_updates"]
    )

    # Delete obsolete chunks after successful updates
    remove_obsolete_chunks(
        collection,
        changes["obsolete"]
    )

    # Verify synchronization
    expected_ids = {
        chunk["chunk_id"]
        for chunk in chunks
    }

    actual_ids = set(
        collection.get(include=[])["ids"]
    )

    if expected_ids != actual_ids:

        raise RuntimeError(
            "Vector synchronization verification failed."
        )

    stats["total_vectors"] = collection.count()

    print("\nSynchronization summary")
    print("-" * 50)

    print(
        "Embeddings generated:",
        stats["embeddings_generated"]
    )

    print(
        "Embeddings reused:",
        stats["unchanged"] + stats["metadata_updates"]
    )

    print(
        "Obsolete vectors removed:",
        stats["obsolete"]
    )

    print(
        "Total stored vectors:",
        stats["total_vectors"]
    )

    return stats


# Execute incremental indexing
def incremental_index():

    print("=" * 60)

    print("AI INTELLIGENCE HUB - INCREMENTAL INDEXING")

    print("=" * 60)

    # Retrieve the complete SQLite knowledge base
    documents = get_documents(limit=None)

    if not documents:

        raise ValueError(
            "Knowledge base is empty."
        )

    chunks = build_chunks(documents)

    if any(
        not isinstance(document["summary"], str)
        or not document["summary"].strip()
        for document in documents
    ):

        raise ValueError(
            "Invalid document content detected."
        )

    client = get_vector_client()

    collection = get_or_create_vector_collection(
        client
    )

    stats = synchronize_chunks(
        collection,
        chunks
    )

    print("\n" + "=" * 60)

    print("INCREMENTAL INDEXING COMPLETED SUCCESSFULLY")

    print("=" * 60)

    return stats


if __name__ == "__main__":

    incremental_index()
