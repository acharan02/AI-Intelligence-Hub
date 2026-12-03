
import json
import hashlib

from date_utils import normalize_date


# Generate a stable document identifier
def generate_document_id(source, link):

    unique_string = f"{source}|{link}"

    document_id = hashlib.sha256(
        unique_string.encode("utf-8")
    ).hexdigest()

    return document_id


# Load JSON data
def load_json(filename):

    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data


# Transform documents into a unified schema
def standardize_document(document, document_type):

    source = document.get("source", "")
    link = document.get("link", "")

    published = document.get("published", "")
    updated = document.get("updated", "")

    standardized_data = {
        "id": generate_document_id(source, link),
        "source": source,
        "type": document_type,
        "title": document.get("title", ""),
        "link": link,
        "summary": document.get("summary", ""),
        "summary_origin": document.get(
              "summary_origin",
              "research_abstract" if document_type == "research" else "unknown"
        ),
        "published": published,
        "published_utc": normalize_date(published),
        "updated": updated,
        "updated_utc": normalize_date(updated),
        "authors": document.get("authors", []),
        "categories": document.get("categories", [])
    }

    return standardized_data


# Combine news articles and research papers
def build_knowledge_base():

    news_articles = load_json("articles.json")
    research_papers = load_json("research_papers.json")

    documents = []

    # Process news articles
    for article in news_articles:

        standardized = standardize_document(
            article, "news"
        )

        documents.append(standardized)

    # Process research papers
    for paper in research_papers:

        standardized = standardize_document(
            paper, "research"
        )

        documents.append(standardized)

    print("News articles loaded:", len(news_articles))
    print("Research papers loaded:", len(research_papers))
    print("Total documents:", len(documents))

    return documents


# Save the unified knowledge base
def save_knowledge_base(documents):

    if not documents:
        print("No documents to save.")
        return

    with open(
        "knowledge_base.json", "w", encoding="utf-8"
    ) as file:

        json.dump(
            documents,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("Knowledge base saved successfully.")


# Main execution block
if __name__ == "__main__":

    documents = build_knowledge_base()

    save_knowledge_base(documents)
