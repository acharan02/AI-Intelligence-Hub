
from contextlib import asynccontextmanager
from typing import Literal
from threading import Lock

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from database import get_connection

from vector_database import (
    get_vector_client,
    COLLECTION_NAME
)

from embedding_generator import load_embedding_model
from llm_client import get_llm_client
from langchain_rag import create_rag_chain


# Initialize shared resources once
@asynccontextmanager
async def lifespan(app: FastAPI):

    client = get_vector_client()

    collection = client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )

    embedding_model = load_embedding_model()

    llm_client = get_llm_client()

    app.state.collection = collection

    app.state.rag_chain = create_rag_chain(
        embedding_model,
        collection,
        llm_client
    )

    app.state.lock = Lock()

    yield


# Initialize FastAPI
app = FastAPI(
    title="AI Intelligence Hub API",
    description="AI news and research RAG application",
    version="1.0.0",
    lifespan=lifespan
)


# Request validation
class QuestionRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    source: Literal[
        "OpenAI",
        "Google AI",
        "Hugging Face",
        "arXiv"
    ] | None = None

    document_type: Literal[
        "news",
        "research"
    ] | None = None

    days: int | None = Field(
        default=None,
        ge=1,
        le=3650
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )


# Health endpoint
@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# Knowledge base statistics
@app.get("/stats")
def get_stats():

    connection = get_connection()

    try:

        total_documents = connection.execute(
            "SELECT COUNT(*) FROM documents"
        ).fetchone()[0]

        total_news = connection.execute(
            "SELECT COUNT(*) FROM documents WHERE type = 'news'"
        ).fetchone()[0]

        total_research = connection.execute(
            "SELECT COUNT(*) FROM documents WHERE type = 'research'"
        ).fetchone()[0]

        return {
            "total_documents": total_documents,
            "total_news": total_news,
            "total_research": total_research,
            "stored_vectors": app.state.collection.count()
        }

    finally:

        connection.close()


# RAG question-answering endpoint
@app.post("/ask")
def ask_question(request: QuestionRequest):

    if not request.question.strip():

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        with app.state.lock:

            response = app.state.rag_chain.invoke(
                request.model_dump()
            )

        return response

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail="Invalid question or search parameters."
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer."
        )
