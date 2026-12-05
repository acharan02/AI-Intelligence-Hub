
# AI Intelligence Hub

An end-to-end AI-powered intelligence platform for collecting,
processing, retrieving and analyzing artificial intelligence news
and research papers using Retrieval-Augmented Generation (RAG).

The application combines automated data engineering, transformer-based
embeddings, semantic search, vector databases and generative AI into
a unified full-stack application.

## Project Status

Version: v1.0.0

Core application development completed.


## Application Screenshots

### Interactive Dashboard

![Dashboard](screenshots/dashboard.png)

### RAG-Based Question Answering

![AI Response](screenshots/rag-response.png)


### FastAPI Documentation

![FastAPI](screenshots/fastapi-docs.png)



## Features

### Data Engineering

- Automated RSS and arXiv API integration.
- Data collection from OpenAI, Google AI and Hugging Face.
- Web scraping and fallback content extraction.
- Publication date normalization.
- Data cleaning and validation.
- SHA-256-based document deduplication.
- Persistent SQLite storage.
- SQL indexing and UPSERT operations.
- End-to-end ETL pipeline.

### Embeddings and Semantic Search

- Fixed-size overlapping text chunking.
- Model-specific tokenization and input validation.
- Local all-MiniLM-L6-v2 embedding model.
- 384-dimensional normalized embeddings.
- Cosine similarity implementation from scratch.
- NumPy-based brute-force semantic search.
- Persistent ChromaDB vector storage.
- HNSW vector indexing.
- Source, document type and publication-date filtering.
- Incremental embedding generation.
- Content hashing and obsolete chunk removal.

### Generative AI and RAG

- Google Gemini API integration.
- Retrieval-Augmented Generation from scratch.
- LangChain Expression Language (LCEL) integration.
- Context construction and prompt engineering.
- Similarity-based context filtering.
- Source-grounded answer generation.
- Inline reference citations and original source links.
- Insufficient-information handling.

### Application Development

- Interactive Streamlit chat interface.
- Knowledge base statistics.
- Configurable metadata filters.
- Session-based chat history.
- FastAPI REST backend.
- Pydantic request validation.
- Interactive Swagger API documentation.
- Docker Compose containerization.
- Persistent database and model-cache volumes.

## System Architecture

```mermaid
flowchart TD
    A[RSS Feeds and arXiv API] --> B[Data Collection]
    B --> C[Cleaning and Deduplication]
    C --> D[(SQLite)]
    D --> E[Text Chunking]
    E --> F[Incremental Change Detection]
    F --> G[Sentence Transformer]
    G --> H[(ChromaDB)]

    I[User] --> J[Streamlit Frontend]
    J --> K[FastAPI Backend]
    K --> L[LangChain RAG Engine]
    L --> M[Query Embedding]
    M --> H
    H --> N[Relevant Context]
    N --> O[Gemini LLM]
    O --> P[Answer with Citations]
    P --> K
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Requests | HTTP and REST API integration |
| Feedparser | RSS and Atom feed parsing |
| BeautifulSoup | HTML parsing and web scraping |
| SQLite | Structured document storage |
| NumPy | Vector computation |
| PyTorch | Neural network inference |
| Sentence Transformers | Text embedding generation |
| ChromaDB | Persistent vector storage |
| Gemini | Large language model |
| LangChain | RAG workflow orchestration |
| Streamlit | Frontend development |
| FastAPI | REST API backend |
| Pydantic | Request validation |
| Uvicorn | ASGI server |
| Docker | Application containerization |
| Docker Compose | Multi-container orchestration |
| Git and GitHub | Version control |

## Project Structure

```text
AI-Intelligence-Hub/
|
|-- news_collector.py
|-- research_collector.py
|-- web_extractor.py
|-- date_utils.py
|-- data_reader.py
|-- data_processor.py
|-- data_cleaner.py
|-- data_deduplicator.py
|-- database.py
|-- database_reader.py
|-- pipeline.py
|
|-- text_chunker.py
|-- embedding_demo.py
|-- embedding_generator.py
|-- similarity.py
|-- semantic_search.py
|-- vector_database.py
|-- vector_search.py
|-- search_filters.py
|-- incremental_indexer.py
|-- evaluate_retrieval.py
|
|-- llm_client.py
|-- rag_engine.py
|-- langchain_rag.py
|
|-- api.py
|-- app.py
|
|-- test_deduplicator.py
|-- test_database.py
|-- test_similarity.py
|-- test_semantic_search.py
|-- test_vector_database.py
|-- test_search_filters.py
|-- test_incremental_indexer.py
|
|-- Dockerfile
|-- compose.yaml
|-- .dockerignore
|-- .gitignore
|-- .env.example
|-- requirements.txt
|-- requirements-docker.txt
|-- README.md
```

## Installation Using Docker

### Prerequisites

- Git
- Docker Desktop with Docker Compose
- Internet connection
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/acharan02/AI-Intelligence-Hub.git
cd AI-Intelligence-Hub
```

### 2. Configure environment variables

Create a `.env` file using `.env.example` as a template.

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
```

Obtain an API key from Google AI Studio.

### 3. Build the Docker image

```bash
docker compose build backend
```

### 4. Initialize the knowledge base

```bash
docker compose run --rm --no-deps backend python pipeline.py
```

This command collects, processes and indexes AI news and
research papers.

### 5. Launch the application

```bash
docker compose up -d
```

### 6. Access the application

- Streamlit: http://localhost:8501
- FastAPI: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

### 7. Refresh the knowledge base

Stop the application before updating the embedded databases.

```bash
docker compose down
docker compose run --rm --no-deps backend python pipeline.py
docker compose up -d
```

Existing documents and unchanged embeddings are preserved
through persistent volumes and incremental indexing.

### 8. Stop the application

```bash
docker compose down
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | API health check |
| GET | /stats | Knowledge base statistics |
| POST | /ask | Generate a RAG-based answer |
| GET | /docs | Interactive API documentation |

### Example API Request

POST /ask

```json
{
    "question": "How does NightFalcon automate cybersecurity?",
    "source": "OpenAI",
    "document_type": "news",
    "days": 30,
    "top_k": 5
}
```

The response contains the generated answer and retrieved
source metadata.

## Development Results

| Metric | Observed Result |
|---|---:|
| Total documents | 45 |
| AI news articles | 25 |
| Research papers | 20 |
| Vector embeddings | 87 |
| Embedding dimensions | 384 |
| Chunk size | 100 words |
| Chunk overlap | 20 words |
| Model token limit | 256 |
| Maximum observed input tokens | 213 |
| Data ingestion execution time | 22.69 seconds |

### Incremental Indexing Performance

During an observed pipeline execution:

- 20 new documents were inserted.
- 39 new embeddings were generated.
- 48 existing embeddings were reused.
- Total stored vectors increased from 48 to 87.
- Embedding computations were reduced by 55.17% compared
  with full re-indexing.

These measurements represent a development dataset and
a specific pipeline execution, not a universal benchmark.

## Testing

The project includes tests for:

- Document deduplication.
- Database UPSERT operations.
- Cosine similarity.
- Semantic retrieval and ranking.
- Vector storage and metadata preservation.
- Source and publication-date filtering.
- Incremental indexing and stale-vector removal.
- Basic retrieval evaluation.

Run the appropriate test scripts after initializing
the knowledge base.

## Current Limitations

- Retrieval is limited to collected news summaries,
  webpage excerpts and research abstracts.
- Generated answers may contain factual or citation errors.
- Similarity thresholds require further evaluation.
- Retrieval evaluation uses a small development dataset.
- Chat history is displayed but not used as conversational memory.
- Automatic ingestion scheduling is not implemented.
- Gemini API availability depends on external service limits.
- The application is designed for local use and is not
  hardened for public production deployment.

## Future Enhancements

- Hybrid keyword and semantic search.
- Cross-encoder reranking.
- Expanded retrieval evaluation.
- Conversational memory.
- Automated ingestion scheduling.
- Authentication and API rate limiting.
- Cloud deployment.
- CI/CD pipelines and application monitoring.

## Data Attribution

News articles and research papers belong to their respective
publishers and authors. Original source URLs are preserved
for attribution and reference.

## Developer

Developed as an independent AI engineering project
demonstrating practical experience in data engineering,
machine learning, generative AI, backend development
and containerization.

GitHub: https://github.com/acharan02
