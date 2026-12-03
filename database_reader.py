
from database import get_documents


def display_documents(documents):

    print("Documents retrieved:", len(documents))

    for index, document in enumerate(
        documents, start=1
    ):

        print(f"\nDocument {index}")

        print("Source:", document["source"])
        print("Type:", document["type"])
        print("Title:", document["title"])
        print("Published:", document["published_utc"])
        print("Link:", document["link"])

        print("-" * 80)


if __name__ == "__main__":

    documents = get_documents(limit=5)

    display_documents(documents)
