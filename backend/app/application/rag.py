"""RAG Pipeline orchestration, chunking, and retrieval."""

import logging
from typing import Any
from uuid import UUID

import tiktoken
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.ai.embeddings import EmbeddingService
from app.infrastructure.ai.llm import LLMService
from app.infrastructure.database.models import DocumentChunk, DocumentPage, Embedding

logger = logging.getLogger(__name__)


def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list[str]:
    """
    Split text into chunks based on token count.
    Uses cl100k_base tokenizer (used by OpenAI text-embedding-3-small).
    """
    if not text.strip():
        return []

    try:
        encoding = tiktoken.get_encoding("cl100k_base")
    except Exception as e:
        logger.warning(f"tiktoken failed to load encoding, falling back to simple split: {e}")
        # Fallback to simple word splitting
        words = text.split()
        chunks = []
        for i in range(0, len(words), chunk_size - chunk_overlap):
            chunks.append(" ".join(words[i : i + chunk_size]))
        return chunks

    tokens = encoding.encode(text)
    chunks = []
    
    # Slide window
    for i in range(0, len(tokens), chunk_size - chunk_overlap):
        chunk_tokens = tokens[i : i + chunk_size]
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)

    return chunks


async def index_document_pages(
    session: AsyncSession,
    embedding_service: EmbeddingService,
    document_id: UUID,
    patient_id: UUID,
    pages: list[DocumentPage],
) -> None:
    """
    Chunk document pages, generate embeddings, and save them to the database.
    """
    # 1. Extract and chunk text
    chunks_to_embed = []
    
    chunk_index = 0
    for page in pages:
        if not page.text.strip():
            continue
            
        text_chunks = chunk_text(page.text, chunk_size=500, chunk_overlap=50)
        for t_chunk in text_chunks:
            # Create DocumentChunk record
            doc_chunk = DocumentChunk(
                document_id=document_id,
                page_start=page.page_number,
                page_end=page.page_number,
                chunk_index=chunk_index,
                text=t_chunk,
                token_count=len(t_chunk.split()), # approximate or use tiktoken if needed
            )
            session.add(doc_chunk)
            chunks_to_embed.append(doc_chunk)
            chunk_index += 1
            
    # Flush to get chunk IDs
    await session.flush()
    
    if not chunks_to_embed:
        return

    # 2. Generate embeddings
    texts_to_embed = [c.text for c in chunks_to_embed]
    embeddings_list = await embedding_service.generate_embeddings(texts_to_embed)

    # 3. Save embeddings
    for doc_chunk, emb_vector in zip(chunks_to_embed, embeddings_list):
        embedding_record = Embedding(
            chunk_id=doc_chunk.id,
            patient_id=patient_id,
            embedding_model=embedding_service.model,
            embedding=emb_vector,
        )
        session.add(embedding_record)


async def semantic_search(
    session: AsyncSession,
    embedding_service: EmbeddingService,
    patient_id: UUID,
    query: str,
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """
    Retrieve top-k document chunks for a given patient based on semantic similarity.
    """
    if not query.strip():
        return []

    # 1. Embed query
    query_embeddings = await embedding_service.generate_embeddings([query])
    if not query_embeddings:
        return []
    query_vector = query_embeddings[0]

    # 2. Vector search using pgvector
    # Use L2 distance (<->) or cosine distance (<=>) or inner product (<#>)
    # We use cosine distance (<=>) for OpenAI embeddings
    stmt = (
        select(DocumentChunk, Embedding.embedding.cosine_distance(query_vector).label("distance"))
        .join(Embedding, Embedding.chunk_id == DocumentChunk.id)
        .where(Embedding.patient_id == patient_id)
        .order_by("distance")
        .limit(top_k)
    )

    result = await session.execute(stmt)
    rows = result.all()

    # 3. Format citations
    citations = []
    for chunk, distance in rows:
        citations.append({
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "page_number": chunk.page_start,
            "text": chunk.text,
            "distance": float(distance),
        })

    return citations


async def generate_grounded_answer(
    session: AsyncSession,
    llm_service: LLMService,
    embedding_service: EmbeddingService,
    patient_id: UUID,
    question: str,
) -> dict[str, Any]:
    """
    Retrieve context and generate an answer grounded in the retrieved documents.
    """
    # 1. Retrieve context
    citations = await semantic_search(session, embedding_service, patient_id, question, top_k=5)

    if not citations:
        return {
            "answer": "I don't have enough information in the patient's medical records to answer this question.",
            "citations": [],
        }

    # 2. Build prompt
    context_text = "\n\n---\n\n".join(
        f"Source {i+1} (Doc {c['document_id']}, Page {c['page_number']}):\n{c['text']}"
        for i, c in enumerate(citations)
    )

    system_prompt = (
        "You are an AI Clinical Copilot assistant. Your job is to answer questions about a patient's "
        "medical history based ONLY on the provided context.\n\n"
        "RULES:\n"
        "1. Base your answer strictly on the provided context.\n"
        "2. If the context does not contain the answer, say 'I don't have enough information in the patient's records to answer this.'\n"
        "3. Do not invent facts or diagnoses.\n"
        "4. Include citations using [Source X] format in your response.\n\n"
        "CONTEXT:\n"
        f"{context_text}"
    )

    user_prompt = f"Question: {question}"

    # 3. Generate answer
    answer = await llm_service.generate_response(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        model="gpt-4o-mini",
        temperature=0.0,
    )

    return {
        "answer": answer,
        "citations": citations,
    }
