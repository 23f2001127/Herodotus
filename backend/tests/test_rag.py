"""Tests for the RAG pipeline."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from uuid import uuid4

from app.application.rag import chunk_text, generate_grounded_answer, index_document_pages, semantic_search
from app.infrastructure.database.models import DocumentChunk, DocumentPage, Embedding


def test_chunk_text():
    """Test text chunking logic."""
    text = "This is a simple test text. " * 100
    chunks = chunk_text(text, chunk_size=20, chunk_overlap=5)
    
    assert len(chunks) > 0
    assert "This is a simple test text." in chunks[0]


@pytest.mark.asyncio
async def test_index_document_pages():
    """Test that pages are chunked and embedded."""
    patient_id = uuid4()
    document_id = uuid4()
    
    pages = [
        DocumentPage(document_id=document_id, page_number=1, text="The patient has type 2 diabetes."),
        DocumentPage(document_id=document_id, page_number=2, text="Prescribed Metformin 500mg daily."),
    ]
    
    mock_embedding_service = AsyncMock()
    mock_embedding_service.generate_embeddings.return_value = [[0.1] * 1536, [0.2] * 1536]
    
    mock_session = AsyncMock()
    
    await index_document_pages(mock_session, mock_embedding_service, document_id, patient_id, pages)
    
    assert mock_session.add.call_count == 4  # 2 chunks + 2 embeddings
    assert mock_session.flush.call_count == 1


@pytest.mark.asyncio
async def test_semantic_search_empty_query():
    """Test semantic search with empty query returns empty list."""
    mock_embedding_service = AsyncMock()
    mock_session = AsyncMock()
    results = await semantic_search(mock_session, mock_embedding_service, uuid4(), "")
    assert results == []


@pytest.mark.asyncio
@patch("app.application.rag.semantic_search")
async def test_generate_grounded_answer(mock_semantic_search):
    """Test grounded answer generation with citations."""
    mock_semantic_search.return_value = [
        {
            "chunk_id": uuid4(),
            "document_id": uuid4(),
            "page_number": 1,
            "text": "The patient has type 2 diabetes.",
            "distance": 0.1,
        }
    ]
    
    mock_llm = AsyncMock()
    mock_llm.generate_response.return_value = "The patient has type 2 diabetes. [Source 1]"
    
    mock_embedding = AsyncMock()
    mock_session = AsyncMock()
    
    response = await generate_grounded_answer(
        session=mock_session,
        llm_service=mock_llm,
        embedding_service=mock_embedding,
        patient_id=uuid4(),
        question="What condition does the patient have?"
    )
    
    assert response["answer"] == "The patient has type 2 diabetes. [Source 1]"
    assert len(response["citations"]) == 1
    assert response["citations"][0]["page_number"] == 1


@pytest.mark.asyncio
@patch("app.application.rag.semantic_search")
async def test_generate_grounded_answer_no_context(mock_semantic_search):
    """Test grounded answer generation without citations."""
    mock_semantic_search.return_value = []
    
    mock_llm = AsyncMock()
    mock_embedding = AsyncMock()
    mock_session = AsyncMock()
    
    response = await generate_grounded_answer(
        session=mock_session,
        llm_service=mock_llm,
        embedding_service=mock_embedding,
        patient_id=uuid4(),
        question="What condition does the patient have?"
    )
    
    assert "don't have enough information" in response["answer"]
    assert len(response["citations"]) == 0
