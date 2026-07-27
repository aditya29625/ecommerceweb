import os
from pypdf import PdfReader
import google.generativeai as genai
import json
from dotenv import load_dotenv

load_dotenv()

def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def parse_profile_with_ai(text):
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    model = genai.GenerativeModel('models/gemini-3-flash-preview')
    
    prompt = f"""
    Convert the following resume text into a structured JSON profile.
    
    Resume Text:
    {text}
    
    JSON Structure required:
    {{
      "personal_info": {{ "full_name": "", "email": "", "phone": "", "location": "", "linkedin": "", "portfolio": "" }},
      "education": [ {{ "degree": "", "institution": "", "location": "", "date": "" }} ],
      "experience": [ {{ "title": "", "company": "", "location": "", "date": "", "description": [] }} ],
      "skills": [],
      "projects": [ {{ "name": "", "description": "" }} ]
    }}
    
    Return ONLY the JSON.
    """
    
    response = model.generate_content(prompt)
    raw_text = response.text.strip()
    if raw_text.startswith("```json"):
        raw_text = raw_text.replace("```json", "").replace("```", "").strip()
    return json.loads(raw_text)

if __name__ == "__main__":
    pdf_path = "/Users/adityasinghrajput/Desktop/Adityacv11.pdf"
    if os.path.exists(pdf_path):
        print(f"Extracting text from {pdf_path}...")
        text = extract_text_from_pdf(pdf_path)
        print("Parsing profile with Gemini...")
        profile_data = parse_profile_with_ai(text)
        
        with open("profile.json", "w") as f:
            json.dump(profile_data, f, indent=2)
        print("profile.json updated successfully!")
    else:
        print(f"Error: Could not find PDF at {pdf_path}")
