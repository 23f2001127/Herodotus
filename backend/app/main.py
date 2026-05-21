import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI

# Initialize FastAPI
app = FastAPI(title="Project Herodotus API", description="Agentic RAG Backend for Clinical Histories")

# Initialize the Groq LLM Client
client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# Connect to ChromaDB
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, "chroma_db")

try:
    chroma_client = chromadb.PersistentClient(path=DB_DIR)
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = chroma_client.get_collection(name="herodotus_patients", embedding_function=sentence_transformer_ef)
    print("Successfully connected to ChromaDB.")
except Exception as e:
    print(f"Warning: Could not connect to ChromaDB. Error: {e}")

# Define the request format the frontend will send
class ChatRequest(BaseModel):
    patient_id: str
    query: str

@app.post("/api/chat")
async def chat_with_history(request: ChatRequest):
    try:
        # 1. Retrieve the top 5 most relevant clinical chunks
        results = collection.query(
            query_texts=[request.query],
            n_results=5,
            where={"patient_id": request.patient_id}
        )

        if not results['documents'] or not results['documents'][0]:
            return {"answer": "I could not find any relevant information in this patient's history.", "context": []}

        # 2. Format the retrieved context WITH their temporal dates
        context_blocks = []
        for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
            context_blocks.append(f"[Date: {meta['encounter_date']}] {doc}")
            
        context_str = "\n\n".join(context_blocks)

        # 3. Build the constrained Clinical Prompt
        system_prompt = """You are an expert clinical AI assistant. Your job is to answer the physician's query based ONLY on the provided chronological patient history.
        - Always cite the dates of the events when summarizing.
        - If the answer requires plotting a trend, list the dates and values clearly.
        - Do not guess or hallucinate outside the provided context."""

        user_prompt = f"""Patient History Context:
{context_str}

Physician's Query: {request.query}"""

        # 4. Generate the synthesis using Groq
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2  # Low temperature prevents medical hallucinations
        )

        return {
            "answer": response.choices[0].message.content,
            "retrieved_context": context_blocks
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))