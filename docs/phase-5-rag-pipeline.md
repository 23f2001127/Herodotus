# Phase 5: RAG Pipeline

Phase 5 introduces the Retrieval-Augmented Generation (RAG) capabilities, laying the foundation for AI-driven clinical insights.

## Delivered Scope

- Document Chunking: `app.application.rag.chunk_text` function implementing sliding-window text chunking using `tiktoken` and the `cl100k_base` encoding, falling back to basic word splitting if `tiktoken` fails.
- Embedding Abstraction: `EmbeddingService` wrapping the OpenAI Embeddings API (`text-embedding-3-small`).
- Database Indexing: Background processing task integrates RAG indexing after text extraction (`index_document_pages`), automatically chunking and vectorizing newly extracted document text.
- Semantic Retrieval: `semantic_search` function retrieving top chunks using PostgreSQL `pgvector` extension with cosine distance `Embedding.embedding.cosine_distance(query_vector)`.
- Grounded Answer Generation: `generate_grounded_answer` queries an `LLMService` (wrapping `gpt-4o-mini`) using dynamically constructed context text, strictly commanding the model to use the context and cite its sources.
- Comprehensive Unit Tests: All RAG logic is isolated and fully unit-tested with mocked embeddings, databases, and LLM clients.

## Implementation Details

- `pyproject.toml` updated to include `openai` and `tiktoken`.
- Configuration: Added `openai_api_key` to the `Settings` class (`.env`).
- Separation of Concerns: The text extraction worker triggers vectorization natively. The DB Schema (`DocumentChunk`, `Embedding`) handles the relationships gracefully.
- Secure RAG: Retrieval is strictly bound to the `patient_id` during search, ensuring there's zero chance of data leaking between patients during semantic retrieval.

## Next Steps

With the RAG pipeline active and testing well, the application now possesses the core infrastructure required to understand and query individual patient data. Phase 6 (Patient Chatbot) will build on this capability by building the conversational interface, while Phase 8 (Clinical Copilot) will directly consume these RAG components.
