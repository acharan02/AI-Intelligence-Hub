
import json

from urllib.parse import urlsplit, urlunsplit
from data_processor import load_json, generate_document_id


# Normalize article URLs
def normalize_url(url):

    parsed = urlsplit(url)

    normalized_url = urlunsplit((
        parsed.scheme.lower(),
        parsed.netloc.lower(),
        parsed.path,
        parsed.query,
        ""
    ))

    return normalized_url


# Detect and remove duplicate documents
def remove_duplicates(documents):

    seen_ids = set()

    unique_documents = []

    duplicate_count = 0

    for document in documents:

        normalized_link = normalize_url(
            document["link"]
        )

        document_id = generate_document_id(
            document["source"],
            normalized_link
        )

        # Check whether the document already exists
        if document_id in seen_ids:

            duplicate_count += 1

            print("Duplicate detected:")
            print("Title:", document["title"])
            print("Source:", document["source"])
            print("-" * 60)

            continue

        # Track the unique identifier
        seen_ids.add(document_id)

        # Preserve original document
        unique_document = document.copy()

        # Assign normalized document identifier
        unique_document["id"] = document_id

        unique_documents.append(unique_document)

    print("Original documents:", len(documents))
    print("Duplicate documents:", duplicate_count)
    print("Unique documents:", len(unique_documents))

    return unique_documents


# Save deduplicated knowledge base
def save_unique_documents(documents):

    if not documents:
        print("No documents to save.")
        return

    with open(
        "final_knowledge_base.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            documents,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Final knowledge base saved successfully.")


# Main execution block
if __name__ == "__main__":

    documents = load_json(
        "cleaned_knowledge_base.json"
    )

    unique_documents = remove_duplicates(documents)

    save_unique_documents(unique_documents)
