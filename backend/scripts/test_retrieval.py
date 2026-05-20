import os
import chromadb
from chromadb.utils import embedding_functions

# Setup paths
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, "chroma_db")

print("Connecting to ChromaDB...")
client = chromadb.PersistentClient(path=DB_DIR)

# Must use the exact same embedding model we used for ingestion
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

collection = client.get_collection(
    name="herodotus_patients",
    embedding_function=sentence_transformer_ef
)

def test_patient_query(patient_id, query):
    print(f"\n--- Searching for: '{query}' in {patient_id} ---")
    
    # The Magic: We filter BY PATIENT FIRST, then do semantic search
    results = collection.query(
        query_texts=[query],
        n_results=3,
        where={"patient_id": patient_id}  # Metadata filtering!
    )
    
    if not results['documents'][0]:
        print("No results found.")
        return

    # Print out the retrieved chunks and their temporal metadata
    for i in range(len(results['documents'][0])):
        text = results['documents'][0][i]
        metadata = results['metadatas'][0][i]
        distance = results['distances'][0][i] # Lower distance = better match
        
        print(f"\n[Match {i+1}] - Distance: {distance:.4f}")
        print(f"Date: {metadata['encounter_date']}")
        print(f"Text: {text}")

if __name__ == "__main__":
    # Let's test it on Patient 093 since we know they have Asthma and Gout
    test_patient_query(
        patient_id="HERODOTUS-093", 
        query="Did the patient have any radiology scans or chest x-rays?"
    )
    
    test_patient_query(
        patient_id="HERODOTUS-093", 
        query="What changes were made to the gout medication (Colchicine)?"
    )