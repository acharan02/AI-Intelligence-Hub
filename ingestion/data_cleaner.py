import json

from bs4 import BeautifulSoup
from urllib.parse import urlparse
from data_processor import load_json

def clean_text(text):

    if not isinstance(text, str):
        return ""

    soup = BeautifulSoup(text, "html.parser")

    cleaned_text = soup.get_text(separator=" ", strip=True)

    cleaned_text = " ".join(cleaned_text.split())

    return cleaned_text

def is_valid_url(url):

    if not isinstance(url, str):
        return False

    if not url or any(char.isspace() for char in url):
        return False

    try:
        parsed = urlparse(url)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.hostname)
        )

    except ValueError:
        return False


def validate_document(document):

    if not isinstance(document, dict):
        print("Reason: Document is not a dictionary.")
        return False

    required_fields = [
        "id",
        "source",
        "type",
        "title",
        "link",
        "summary"
    ]

    for field in required_fields:

        value = document.get(field)

        if not isinstance(value, str) or not value.strip():

            print("Source:", document.get("source", "Unknown"))
            print("Title:", document.get("title", "Unknown"))
            print(f"Reason: Missing or invalid field '{field}'")
            print("-" * 80)

            return False

    if document["type"] not in ("news", "research"):

        print("Source:", document["source"])
        print("Title:", document["title"])
        print("Reason: Invalid document type.")
        print("-" * 80)

        return False

    if not is_valid_url(document["link"]):

        print("Source:", document["source"])
        print("Title:", document["title"])
        print("Link:", document["link"])
        print("Reason: Invalid URL.")
        print("-" * 80)

        return False

    return True


def clean_document(document):

    if not isinstance(document, dict):
        return None

    cleaned_document = document.copy()

    cleaned_document["title"] = clean_text(
        document.get("title", "")
    )

    cleaned_document["summary"] = clean_text(
        document.get("summary", "")
    )

    if not validate_document(cleaned_document):
        return None

    return cleaned_document

def clean_knowledge_base(documents):

    cleaned_documents = []
    rejected_count = 0

    for document in documents:

        cleaned = clean_document(document)

        if cleaned is None:
            rejected_count += 1
        else:
            cleaned_documents.append(cleaned)

    print("Original documents:", len(documents))
    print("Valid documents:", len(cleaned_documents))
    print("Rejected documents:", rejected_count)

    return cleaned_documents

def save_cleaned_data(documents):

    if not documents:
        print("No valid documents to save.")
        return

    with open(
        "cleaned_knowledge_base.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            documents,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Cleaned knowledge base saved successfully.")

if __name__ == "__main__":

    documents = load_json("knowledge_base.json")

    cleaned_documents = clean_knowledge_base(documents)

    save_cleaned_data(cleaned_documents)