import os
import json
import re
import chromadb
from chromadb.utils import embedding_functions

# 1. Setup Paths
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_DIR = os.path.join(BASE_DIR, "chroma_db")

# 2. Initialize ChromaDB
print("Initializing ChromaDB...")
client = chromadb.PersistentClient(path=DB_DIR)

# 3. Setup the Embedding Function
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

# 4. Create or load our database collection
collection = client.get_or_create_collection(
    name="herodotus_patients",
    embedding_function=sentence_transformer_ef
)

def ingest_dataset():
    print("Starting Time-Aware Chunking and Ingestion...")
    
    date_pattern = re.compile(r"(\d{4}-\d{2}-\d{2})")
    
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.json')]
    total_files = len(files)
    processed = 0

    for filename in files:
        filepath = os.path.join(DATA_DIR, filename)
        
        with open(filepath, "r") as f:
            try:
                patient_data = json.load(f)
            except json.JSONDecodeError:
                print(f"Skipping {filename}: Invalid JSON format.")
                continue
            
        patient_id = patient_data.get("patient_id", f"UNKNOWN_{processed}")
        
        # --- THE FIX: Robust Key Fallbacks ---
        raw_text = patient_data.get("clinical_history_raw_text")
        if not raw_text:
            raw_text = patient_data.get("clinical_history") or patient_data.get("history") or patient_data.get("raw_text")
            
        if not raw_text or not isinstance(raw_text, str):
            print(f"Skipping {filename}: Could not find the text block.")
            continue
            
        # Ensure demographics exists before accessing age
        demographics = patient_data.get("demographics", {})
        age = demographics.get("age", 0)
        
        # Split by double newline
        blocks = raw_text.split("\n\n")
        current_date = "Baseline (Initial Visit)"
        
        for i, block in enumerate(blocks):
            block = block.strip()
            if not block:
                continue
                
            match = date_pattern.search(block)
            if match:
                current_date = match.group(1)
                
            chunk_id = f"{patient_id}_chunk_{i}"
            
            metadata = {
                "patient_id": patient_id,
                "encounter_date": current_date,
                "age_at_ingestion": age
            }
            
            collection.add(
                documents=[block],
                metadatas=[metadata],
                ids=[chunk_id]
            )
            
        processed += 1
        if processed % 10 == 0:
            print(f"Processed {processed}/{total_files} patients...")

    print(f"\nSuccess! All valid patients ingested into ChromaDB at {DB_DIR}")
    print(f"Total chunks stored: {collection.count()}")

if __name__ == "__main__":
    ingest_dataset()