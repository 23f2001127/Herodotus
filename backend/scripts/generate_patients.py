import os
import json
import random
import time
from openai import OpenAI

# Initialize the client but point the base_url to Groq's free API
client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# A pool of conditions to mix and match for a realistic, diverse dataset
CONDITIONS_POOL = [
    ["Type 2 Diabetes", "Hypertension", "Hyperlipidemia"],
    ["Coronary Artery Disease", "Heart Failure", "Chronic Kidney Disease"],
    ["Asthma", "Allergic Rhinitis", "Mild Gout"],
    ["Hypothyroidism", "Osteoarthritis", "Vitamin D Deficiency"],
    ["Gastroesophageal Reflux Disease (GERD)", "Anxiety Disorder", "Obesity"],
    ["Migraine", "Insomnia", "Irritable Bowel Syndrome (IBS)"]
]

SYSTEM_PROMPT = """You are an expert medical data generator. Your job is to generate a highly detailed, realistic, and messy longitudinal clinical history for a synthetic patient. 
The data must look like a collection of real clinical text notes, lab results, and radiology reports gathered over a 3 to 5 year period.

Incorporate realistic medical abbreviations (e.g., 'Pt c/o SOB', 'Hx of HTN', 'b.i.d.', 'p.r.n.').
Ensure that medications change over time in response to the lab values (e.g., if HbA1c rises, Metformin is increased or Insulin is added).
Include at least one text-based radiology or diagnostic scan report (e.g., Chest X-Ray, Echo, or CT scan findings described in text)."""

def generate_patient_prompt(patient_id, conditions):
    return f"""Generate a comprehensive longitudinal medical file for Patient ID: HERODOTUS-{patient_id:03d}.
Primary Conditions to simulate: {', '.join(conditions)}.

The output MUST be a valid JSON object matching this exact structure:
{{
  "patient_id": "HERODOTUS-{patient_id:03d}",
  "demographics": {{
    "age": {random.randint(25, 82)},
    "gender": "{random.choice(['Male', 'Female'])}",
    "occupation": "Synthetic Profile"
  }},
  "clinical_history_raw_text": "Insert a massive, multi-paragraph chronological string containing all clinical notes from 2022 to 2026. Include dates for doctor visits, messy progress notes, subjective patient complaints, objective vitals, drug adjustments, and embedded text reports of blood panels or imaging scans (like X-Rays/CTs)."
}}

Return ONLY the raw JSON object. Do not wrap it in markdown code blocks like ```json."""

def create_dataset(total_patients=100):
    print(f"Starting generation of {total_patients} synthetic patient profiles using Groq...")
    
    for i in range(1, total_patients + 1):
        filename = os.path.join(OUTPUT_DIR, f"patient_{i:03d}.json")
        
        # Makes the script resumesable if it fails halfway
        if os.path.exists(filename):
            continue
            
        # Rotate through our condition pools to get an even split
        conditions = CONDITIONS_POOL[(i - 1) % len(CONDITIONS_POOL)]
        
        print(f"Generating patient {i}/{total_patients} with conditions: {conditions}...")
        
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Free model
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": generate_patient_prompt(i, conditions)}
                ],
                temperature=0.7,
                response_format={"type": "json_object"} # Forces the model to return valid JSON
            )
            
            raw_json = json.loads(response.choices[0].message.content)
            
            with open(filename, "w") as f:
                json.dump(raw_json, f, indent=2)
            time.sleep(1.5)
            
        except Exception as e:
            print(f"Error generating patient {i}: {e}")
            print("Pausing for 5 seconds before retrying...")
            time.sleep(5)

if __name__ == "__main__":
    create_dataset(100)