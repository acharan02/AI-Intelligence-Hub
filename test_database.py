
import tempfile
from pathlib import Path

import database
from data_processor import generate_document_id


def test_upsert():

    original_db_name = database.DB_NAME

    try:

        with tempfile.TemporaryDirectory() as temp_dir:

            database.DB_NAME = str(
                Path(temp_dir) / "test.db"
            )

            database.initialize_database()

            document = {
                "id": generate_document_id(
                    "Test Source",
                    "https://example.com/article"
                ),
                "source": "Test Source",
                "type": "news",
                "title": "Test AI Article",
                "link": "https://example.com/article",
                "summary": "Original article summary.",
                "summary_origin": "test"
            }

            # Insert first document
            database.upsert_documents([document])

            # Modify existing document
            updated_document = document.copy()

            updated_document["summary"] = (
                "Updated article summary."
            )

            # Create a new document
            new_document = document.copy()

            new_document["link"] = (
                "https://example.com/new-article"
            )

            new_document["id"] = generate_document_id(
                new_document["source"],
                new_document["link"]
            )

            new_document["title"] = "New AI Article"

            # Update one document and insert another
            database.upsert_documents([
                updated_document,
                new_document
            ])

            connection = database.get_connection()

            try:

                count = connection.execute(
                    "SELECT COUNT(*) FROM documents"
                ).fetchone()[0]

                summary = connection.execute(
                    """
                    SELECT summary
                    FROM documents
                    WHERE id = ?
                    """,
                    (document["id"],)
                ).fetchone()[0]

                assert count == 2

                assert summary == "Updated article summary."

                print("UPSERT test passed.")

            finally:

                connection.close()

    finally:

        database.DB_NAME = original_db_name


if __name__ == "__main__":

    test_upsert()
