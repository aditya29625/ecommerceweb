# Indeed Auto-Apply & AI Resume Tailoring Bot 🚀

An automated system designed to streamline your job application process on Indeed. It supports two modes of operation:
1. **Basic Auto-Apply**: A fast, browser-controlled automation using Camoufox (an anti-detection Firefox browser) to apply to "Indeed Apply" postings.
2. **Pro AI-Powered Auto-Apply**: An advanced automation using Google Chrome (via Playwright) that scrapes the Job Description (JD), leverages Gemini AI to tailor your resume specifically to the job, generates a professional PDF resume on-the-fly, uploads it, and uses AI to answer custom screening questions.

---

## 🌟 Features

### 🔹 Basic Bot (`indeed_bot.py`)
* **Anti-Bot Bypass**: Uses Camoufox to navigate anti-scraping protections (like Cloudflare and Captchas).
* **Multi-Step Form Wizard**: Automates clicking through the Indeed application steps (contact info, resume selection, application review).
* **Automatic Session Preservation**: Keeps you logged in by preserving cookies and session states inside a local profile.

### 🔹 Pro Bot (`job_bot_pro.py`)
* **Dynamic Job Description Scraping**: Automatically extracts requirements and responsibilities directly from the active job card.
* **Gemini-Powered Resume Tailoring**: Automatically aligns your experience bullet points, professional summary, and skills list with the JD keywords using Google's Gemini AI.
* **On-the-Fly PDF Engine**: Uses `fpdf2` to build a clean, modern, and print-ready PDF resume for each individual application.
* **AI screening Questions**: Solves custom questions (e.g., *"How many years of experience do you have with Python?"*) by parsing your profile and calculating the correct answers dynamically.

---

## 📋 Prerequisites

* **Python 3.9+**
* **Google Chrome** (for Pro version Chrome automation)
* **Google Gemini API Key** (for Pro version AI generation)
* An active **Indeed Account** (with a basic profile completed)

---

## ⚙️ Setup Instructions

### 1. Clone & Install Dependencies
Initialize a virtual environment and install the required libraries:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
camoufox fetch
```

### 2. Configure Your Profile (`profile.json`)
Open `profile.json` and fill in your actual education, experience, contact details, and projects. This acts as the "source of truth" that the AI references to tailor your application:
```json
{
  "personal_info": {
    "full_name": "Your Name",
    "email": "youremail@example.com",
    "phone": "+91-XXXXXXXXXX",
    "location": "City, Country",
    "linkedin": "https://linkedin.com/in/username",
    "portfolio": "https://github.com/username"
  },
  "experience": [
    {
      "title": "Software Engineer",
      "company": "Company Name",
      "location": "City, Country",
      "date": "08/2024 – Present",
      "description": [
        "Core achievement bullet points..."
      ]
    }
  ],
  "skills": ["Python", "JavaScript", "React", "Docker"],
  "projects": []
}
```

### 3. Setup Environment Variables (`.env`)
Create a `.env` file in the root directory and add your Google Gemini API key:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
```
> You can obtain a free Gemini API key at Google AI Studio.

### 4. Configure Search Parameters (`config.yaml`)
Customize your target job title, location, and preferred region:
```yaml
search:
  base_url: "https://in.indeed.com/jobs?q=software+engineer&l=India"
  start: 0
  end: 50

camoufox:
  user_data_dir: "user_data_dir"
  language: "in" # Country subdomain (e.g. 'in' for India, 'us' for USA)
```

---

## 🚀 Usage

### Option A: Basic Auto-Apply Bot
Runs a background automation that applies with your default pre-uploaded Indeed resume.
1. Start the bot:
   ```bash
   python indeed_bot.py
   ```
2. If it is your first run, a browser window will open. **Log in manually** to Indeed to save your cookies in `user_data_dir`.
3. Restart the bot. It will run automatically using your cached session.

### Option B: Pro AI-Powered Bot (Chrome Profile Integration)
Scrapes job details, customizes your resume, generates the PDF, and automatically uploads it.
1. Ensure your local Google Chrome path is correct in `job_bot_pro.py`:
   * **macOS default**: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
   * **Windows default**: Update `CHROME_PATH` to your local `chrome.exe` path.
2. Run the Pro application:
   ```bash
   python job_bot_pro.py
   ```
3. The bot launches Chrome using your default Chrome profile, meaning you are likely already logged in. It will process search results and apply on your behalf.

---

## 📂 Repository Structure

* `indeed_bot.py`: Basic Indeed automation using Camoufox.
* `job_bot_pro.py`: Pro AI-powered automation using Chromium and Gemini.
* `resume_engine.py`: Core logic for tailoring resumes and compiling PDF resumes.
* `extract_profile.py`: Helper script to automatically parse a PDF resume into the `profile.json` format using Gemini.
* `config.yaml`: Configuration settings for search parameters and subdomains.
* `profile.json`: Structured source details of your work history.
* `requirements.txt`: Python package requirements list.

---

## ⚠️ Disclaimer
This tool is for educational purposes only. Automated scraping and application submission may violate Indeed's Terms of Service. Use this bot responsibly, set reasonable delays, and monitor applications to avoid account restriction.