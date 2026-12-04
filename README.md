# AI Intelligence Hub

## Project Overview

AI Intelligence Hub is an AI-powered news and research intelligence platform under development. It aims to help users stay informed about the latest developments in artificial intelligence and technology by automatically collecting information from multiple reliable sources.

The project will eventually integrate Large Language Models (LLMs) and Retrieval-Augmented Generation (RAG) to provide intelligent, context-aware and source-grounded responses.

## Problem Statement

Keeping up with rapidly evolving AI news, research papers, model releases and technological innovations across multiple websites is time-consuming and inefficient.

This project aims to centralize information collection and enable intelligent information retrieval through a unified platform.

## Implemented Features

- Automated news collection using RSS feeds
- Multi-source data ingestion
- Structured article extraction
- JSON-based persistent storage
- JSON serialization and deserialization
- Offline access to previously collected articles
- Reusable news collection functions
- HTTP response validation
- Request timeout handling
- Exception handling and fault tolerance
- Protection against incomplete data overwrites

## Supported News Sources

- OpenAI
- Google AI
- Hugging Face

## Technologies Used

- Python
- Feedparser
- Requests
- JSON
- Git and GitHub

## Current Architecture

RSS Sources → HTTP Requests → Feed Parsing → Article Extraction → Structured Data → JSON Storage → Data Reader

## Project Structure

```
AI Intelligence Hub/
├── news_collector.py
├── data_reader.py
├── requirements.txt
├── .gitignore
└── README.md
```

The articles.json file is generated automatically after successful news collection.

## Installation and Usage

Create a Python virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
```

Collect AI news:

```powershell
python news_collector.py
```

Read stored articles:

```powershell
python data_reader.py
```

## Development Roadmap
### Phase 1 — Data Ingestion and Preprocessing

- [x] RSS news collection
- [x] Research paper collection
- [x] Web scraping and fallback extraction
- [x] Date normalization
- [x] Unified document schema
- [x] Data cleaning and validation
- [x] Duplicate detection
- [x] SQLite database integration
- [x] UPSERT operations
- [x] Database retrieval and indexing
- [x] End-to-end ETL pipeline

### Phase 2 — Embeddings and Semantic Search

- [x] Text chunking
- [x] Tokenization
- [x] Embedding model integration
- [x] Vector representations
- [x] Cosine similarity
- [x] Semantic search from scratch
- [x] ChromaDB persistent vector storage
- [ ] ChromaDB similarity search and final validation
- [ ] Metadata-based semantic retrieval
- [ ] Incremental embedding generation
- [ ] Retrieval quality evaluation
- [ ] End-to-end pipeline integration

### Phase 3 — Generative AI and RAG

- [ ] LLM API integration
- [ ] RAG implementation from scratch
- [ ] Prompt engineering
- [ ] LangChain integration
- [ ] Context retrieval
- [ ] Source citations
- [ ] RAG evaluation

### Phase 4 — Application Development and Deployment

- [ ] Automated data collection scheduling
- [ ] FastAPI backend
- [ ] Streamlit dashboard
- [ ] Logging and monitoring
- [ ] Docker containerization
- [ ] Application deployment

## Project Status

Under active development.

Current milestone: Phase 1 – Step 12, News Data Ingestion and Fault Tolerance.