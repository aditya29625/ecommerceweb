import json
import os
from fpdf import FPDF
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class ResumeEngine:
    def __init__(self, profile_path="profile.json"):
        with open(profile_path, "r") as f:
            self.base_profile = json.load(f)
        
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('models/gemini-3-flash-preview')
        else:
            self.model = None

    def tailor_resume_data(self, job_description):
        if not self.model:
            print("Warning: GOOGLE_API_KEY not found. Using base profile without tailoring.")
            return self.base_profile

        prompt = f"""
        You are an expert resume writer. Tailor the following user profile to match the job description perfectly.
        
        Job Description:
        {job_description}
        
        User Profile:
        {json.dumps(self.base_profile, indent=2)}
        
        Instructions:
        1. Keep the personal info, education, and dates exactly as they are.
        2. Rewrite the 'description' bullet points for each experience to highlight relevant skills and keywords from the job description.
        3. Reorder or filter the 'skills' list to prioritize what the JD asks for.
        4. Add a 'summary' section (around 3 sentences) that summarizes why the user is a perfect match for THIS specific role.
        5. Return the result ONLY as a valid JSON object matching the input structure (plus the 'summary' field).
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Basic cleanup of markdown if model returns it
            text = response.text.strip()
            if text.startswith("```json"):
                text = text.replace("```json", "").replace("```", "").strip()
            return json.loads(text)
        except Exception as e:
            print(f"Error tailoring resume with AI: {e}")
            return self.base_profile

    def generate_pdf(self, tailored_data, output_path="tailored_resume.pdf"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # Header
        info = tailored_data['personal_info']
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, info['full_name'], ln=True, align='C')
        pdf.set_font("Arial", '', 10)
        contact = f"{info['email']} | {info['phone']} | {info['location']}"
        pdf.cell(0, 5, contact, ln=True, align='C')
        links = f"{info.get('linkedin', '')} | {info.get('portfolio', '')}"
        pdf.cell(0, 5, links, ln=True, align='C')
        pdf.ln(5)

        # Summary
        if 'summary' in tailored_data:
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 10, "Professional Summary", ln=True)
            pdf.set_font("Arial", '', 10)
            pdf.multi_cell(0, 5, tailored_data['summary'])
            pdf.ln(5)

        # Experience
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Experience", ln=True)
        for exp in tailored_data['experience']:
            pdf.set_font("Arial", 'B', 11)
            pdf.cell(0, 7, f"{exp['title']} - {exp['company']}", ln=True)
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(0, 5, f"{exp['location']} | {exp['date']}", ln=True)
            pdf.set_font("Arial", '', 10)
            for bullet in exp['description']:
                pdf.multi_cell(0, 5, f"- {bullet}")
            pdf.ln(2)

        # Skills
        pdf.ln(3)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Skills", ln=True)
        pdf.set_font("Arial", '', 10)
        skills_text = ", ".join(tailored_data['skills'])
        pdf.multi_cell(0, 5, skills_text)

        # Education
        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, "Education", ln=True)
        for edu in tailored_data['education']:
            pdf.set_font("Arial", 'B', 11)
            pdf.cell(0, 7, f"{edu['degree']}", ln=True)
            pdf.set_font("Arial", '', 10)
            pdf.cell(0, 5, f"{edu['institution']} | {edu['date']}", ln=True)

        pdf.output(output_path)
        return output_path

    def answer_question(self, question_text, job_description):
        if not self.model:
            return "N/A"

        prompt = f"""
        Answer the following application question based on the user's profile and the job description.
        
        User Profile:
        {json.dumps(self.base_profile, indent=2)}
        
        Job Description:
        {job_description}
        
        Question:
        {question_text}
        
        Instructions:
        1. Be concise (max 2 sentences or a number if asked).
        2. Be honest but highlight the best match.
        3. If it's a 'years of experience' question, calculate it from the profile.
        4. Return ONLY the answer text.
        """
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error answering question with AI: {e}")
            return "N/A"

if __name__ == "__main__":
    # Test script
    engine = ResumeEngine()
    test_jd = "Looking for a Software Engineer with expertise in Python, FastAPI and Cloud technologies."
    tailored = engine.tailor_resume_data(test_jd)
    engine.generate_pdf(tailored, "test_resume.pdf")
    print("Test resume generated.")
