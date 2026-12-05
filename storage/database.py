
import sqlite3
import json
import os

from datetime import datetime, timezone, timedelta
from data_processor import load_json


# Database configuration
DB_NAME = os.getenv(
    "SQLITE_DB_PATH",
    "ai_intelligence_hub.db"
)


# Establish database connection
def get_connection():

    connection = sqlite3.connect(DB_NAME)

    return connection


# Initialize database and table

def initialize_database():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        # Create documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (

                id TEXT PRIMARY KEY NOT NULL,

                source TEXT NOT NULL,

                type TEXT NOT NULL
                    CHECK (type IN ('news', 'research')),

                title TEXT NOT NULL,

                link TEXT NOT NULL,

                summary TEXT NOT NULL,

                summary_origin TEXT NOT NULL,

                published TEXT,

                published_utc TEXT,

                updated TEXT,

                updated_utc TEXT,

                authors TEXT NOT NULL DEFAULT '[]',

                categories TEXT NOT NULL DEFAULT '[]',

                first_seen_at TEXT NOT NULL,

                last_seen_at TEXT NOT NULL
            )
        """)

        # Index 1: Publication date
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_published
            ON documents(published_utc DESC)
        """)

        # Index 2: Source and publication date
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_source_date
            ON documents(source, published_utc DESC)
        """)

        # Index 3: Document type and publication date
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_type_date
            ON documents(type, published_utc DESC)
        """)

        connection.commit()

        print("Database initialized successfully.")

    finally:

        connection.close()



# Convert document into database-compatible values
def prepare_document(document, timestamp):

    return (
        document["id"],
        document["source"],
        document["type"],
        document["title"],
        document["link"],
        document["summary"],
        document.get("summary_origin", "unknown"),
        document.get("published"),
        document.get("published_utc"),
        document.get("updated"),
        document.get("updated_utc"),
        json.dumps(
            document.get("authors", []),
            ensure_ascii=False
        ),
        json.dumps(
            document.get("categories", []),
            ensure_ascii=False
        ),
        timestamp,
        timestamp
    )


# Insert documents into SQLite

def upsert_documents(documents):

    if not documents:
        print("No documents available for storage.")
        return

    connection = get_connection()

    try:

        cursor = connection.cursor()

        # Start a write transaction
        cursor.execute("BEGIN IMMEDIATE")

        # Generate ingestion timestamp
        timestamp = datetime.now(
            timezone.utc
        ).isoformat(timespec="seconds")

        # Prepare database records
        records = [
            prepare_document(document, timestamp)
            for document in documents
        ]

        # Count existing documents
        before_count = cursor.execute(
            "SELECT COUNT(*) FROM documents"
        ).fetchone()[0]

        # UPSERT query
        query = """
            INSERT INTO documents (
                id,
                source,
                type,
                title,
                link,
                summary,
                summary_origin,
                published,
                published_utc,
                updated,
                updated_utc,
                authors,
                categories,
                first_seen_at,
                last_seen_at
            )
            VALUES (
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?
            )

            ON CONFLICT(id)

            DO UPDATE SET
                title = excluded.title,
                link = excluded.link,
                summary = excluded.summary,
                summary_origin = excluded.summary_origin,
                published = excluded.published,
                published_utc = excluded.published_utc,
                updated = excluded.updated,
                updated_utc = excluded.updated_utc,
                authors = excluded.authors,
                categories = excluded.categories,
                last_seen_at = excluded.last_seen_at
        """

        # Execute bulk UPSERT
        cursor.executemany(query, records)

        # Count documents after UPSERT
        after_count = cursor.execute(
            "SELECT COUNT(*) FROM documents"
        ).fetchone()[0]

        # Calculate ingestion statistics
        new_documents = after_count - before_count

        existing_documents = (
            len(records) - new_documents
        )

        # Commit transaction
        connection.commit()

        print("Documents processed:", len(records))
        print("New documents inserted:", new_documents)
        print("Existing documents processed:", existing_documents)
        print("Total documents in database:", after_count)

    except Exception as error:

        connection.rollback()

        print("Database UPSERT failed:", error)

        raise

    finally:

        connection.close()


# Retrieve documents using optional filters
def get_documents(
    document_type=None,
    source=None,
    days=None,
    keyword=None,
    limit=10
):

    query = "SELECT * FROM documents"

    conditions = []
    parameters = []

    # Filter by document type
    if document_type is not None:

        if document_type not in ("news", "research"):
            raise ValueError("Invalid document type.")

        conditions.append("type = ?")
        parameters.append(document_type)

    # Filter by source
    if source is not None:

        conditions.append("source = ?")
        parameters.append(source)

    # Filter by publication date
    if days is not None:

        if not isinstance(days, int) or days <= 0:
            raise ValueError(
                "Days must be a positive integer."
            )

        current_time = datetime.now(timezone.utc)

        cutoff_date = current_time - timedelta(days=days)

        conditions.append(
            "published_utc BETWEEN ? AND ?"
        )

        parameters.append(
            cutoff_date.isoformat(timespec="seconds")
        )

        parameters.append(
            current_time.isoformat(timespec="seconds")
        )

    # Filter by keyword
    if keyword is not None and keyword.strip():

        conditions.append(
            """
            (
                instr(lower(title), lower(?)) > 0
                OR
                instr(lower(summary), lower(?)) > 0
            )
            """
        )

        parameters.extend([
            keyword.strip(),
            keyword.strip()
        ])

    # Combine optional filtering conditions
    if conditions:

        query += " WHERE " + " AND ".join(conditions)

    # Sort newest documents first
    query += " ORDER BY published_utc DESC, id ASC"

    # Limit the number of results
    if limit is not None:

        if not isinstance(limit, int) or limit <= 0:
            raise ValueError(
                "Limit must be a positive integer."
            )

        query += " LIMIT ?"

        parameters.append(limit)

    # Execute database query
    connection = get_connection()

    try:

        connection.row_factory = sqlite3.Row

        cursor = connection.cursor()

        cursor.execute(query, parameters)

        rows = cursor.fetchall()

        documents = []

        # Convert database rows into dictionaries
        for row in rows:

            document = dict(row)

            document["authors"] = json.loads(
                document["authors"]
            )

            document["categories"] = json.loads(
                document["categories"]
            )

            documents.append(document)

        return documents

    finally:
     cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_published
            ON documents(published_utc DESC)
        """)

    cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_source_date
            ON documents(source, published_utc DESC)
        """)

    cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_type_date
            ON documents(type, published_utc DESC)
        """)
    
    connection.commit()



# Main execution block
if __name__ == "__main__":

    initialize_database()

    documents = load_json(
        "final_knowledge_base.json"
    )

    print("Documents loaded:", len(documents))

    upsert_documents(documents)
