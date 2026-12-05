
import subprocess
import sys
import time
import tempfile

from pathlib import Path
from datetime import datetime, timezone

from data_processor import load_json
from database import initialize_database, upsert_documents


PROJECT_DIR = Path(__file__).resolve().parent


# Execute and verify an individual pipeline stage
def run_stage(script_name, output_file, working_dir):

    print("\n" + "=" * 70)
    print("Executing:", script_name)
    print("=" * 70, flush=True)

    script_path = PROJECT_DIR / script_name

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=working_dir,
        check=True
    )

    # Verify that the stage generated fresh output
    output_path = Path(working_dir) / output_file

    if not output_path.is_file():

        raise RuntimeError(
            f"Expected output was not created: {output_file}"
        )

    # Validate JSON output
    documents = load_json(output_path)

    if not isinstance(documents, list) or not documents:

        raise ValueError(
            f"Invalid or empty output: {output_file}"
        )

    print("Stage completed successfully.")
    print("Records generated:", len(documents))

    return documents


# Execute the complete ingestion pipeline
def run_pipeline():

    start_time = time.perf_counter()

    print("=" * 70)
    print("AI INTELLIGENCE HUB - DATA INGESTION PIPELINE")
    print("=" * 70)

    print(
        "Started at:",
        datetime.now(timezone.utc).isoformat(
            timespec="seconds"
        )
    )

    # Isolate intermediate JSON files
    with tempfile.TemporaryDirectory() as temp_dir:

        # Stage 1: Collect news
        run_stage(
            "news_collector.py",
            "articles.json",
            temp_dir
        )

        # Stage 2: Collect research
        run_stage(
            "research_collector.py",
            "research_papers.json",
            temp_dir
        )

        # Stage 3: Transform documents
        run_stage(
            "data_processor.py",
            "knowledge_base.json",
            temp_dir
        )

        # Stage 4: Clean documents
        run_stage(
            "data_cleaner.py",
            "cleaned_knowledge_base.json",
            temp_dir
        )

        # Stage 5: Remove duplicates
        documents = run_stage(
            "data_deduplicator.py",
            "final_knowledge_base.json",
            temp_dir
        )

        # Stage 6: Store documents
        print("\nInitializing database...")

        initialize_database()

        upsert_documents(documents)

    # Display execution summary
    elapsed_time = time.perf_counter() - start_time

    print("\n" + "=" * 70)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("Documents processed:", len(documents))
    print(f"Execution time: {elapsed_time:.2f} seconds")
    print("=" * 70)


# Main execution block
if __name__ == "__main__":

    try:

        if Path.cwd().resolve() != PROJECT_DIR:
            raise RuntimeError(
                "Run pipeline.py from the project directory."
            )

        # Phase 1: Data ingestion
        run_pipeline()

        # Phase 2: Incremental vector indexing
        from incremental_indexer import incremental_index

        incremental_index()

        print("\nKNOWLEDGE BASE UPDATED SUCCESSFULLY")

    except Exception as error:

        print("\nPIPELINE FAILED")
        print("Error:", error)

        sys.exit(1)