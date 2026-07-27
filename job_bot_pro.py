"""
Indeed Pro: AI-Powered Auto-Apply Bot
------------------------------------
Features:
- Scrapes Job Description (JD)
- Tailors resume to JD using Gemini AI
- Generates a fresh PDF for each application
- Answers screening questions using AI
"""
import yaml
import time
import os
import logging
from datetime import datetime
import json
from playwright.sync_api import sync_playwright
from resume_engine import ResumeEngine
from dotenv import load_dotenv

load_dotenv()

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

# Chrome paths for Mac
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
USER_DATA_DIR = os.path.expanduser("~/Library/Application Support/Google/Chrome")
PROFILE_NAME = "Default" # Change if you use a different profile

language = config.get("camoufox", {}).get("language", "in")

# Initialize AI Engine
engine = ResumeEngine()

def setup_logger():
    logger = logging.getLogger("indeed_pro")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        fh = logging.FileHandler("indeed_pro.log")
        formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s')
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    return logger

def collect_indeed_apply_links(page, language):
    links = []
    job_cards = page.query_selector_all('div[data-testid="slider_item"]')
    for card in job_cards:
        indeed_apply = card.query_selector('[data-testid="indeedApply"]')
        if indeed_apply:
            link = card.query_selector('a.jcs-JobTitle')
            if link:
                job_url = link.get_attribute('href')
                if job_url:
                    if job_url.startswith('/'):
                        job_url = f"https://{language}.indeed.com{job_url}"
                    links.append(job_url)
    return links

def apply_to_job(browser, job_url, logger):
    page = browser.new_page()
    try:
        page.goto(job_url)
        page.wait_for_load_state("domcontentloaded")
        time.sleep(3)

        # 1. Extract Job Description
        jd_element = page.query_selector('#jobDescriptionText')
        jd_text = jd_element.inner_text() if jd_element else ""
        if not jd_text:
            logger.warning(f"Could not extract JD for {job_url}")
            jd_text = "Software Engineer position" # Fallback

        # 2. Tailor Resume
        logger.info(f"Tailoring resume for {job_url}...")
        tailored_data = engine.tailor_resume_data(jd_text)
        pdf_path = f"resume_{int(time.time())}.pdf"
        engine.generate_pdf(tailored_data, pdf_path)
        abs_pdf_path = os.path.abspath(pdf_path)

        # 3. Start Application
        apply_btn = page.query_selector('button:visible:has-text("Apply"), button:visible:has-text("Postuler")')
        if not apply_btn:
            # Try searching by testid
            apply_btn = page.query_selector('[data-testid="indeedApplyButton"]')
        
        if not apply_btn:
            logger.warning(f"Apply button not found for {job_url}")
            page.close()
            return False

        apply_btn.click()
        time.sleep(5)

        # 4. Handle the Wizard
        start_time = time.time()
        while time.time() - start_time < 120: # 2 minute limit per job
            current_url = page.url
            
            # Check for Resume Upload
            upload_input = page.query_selector('input[type="file"]')
            if upload_input:
                logger.info("Uploading tailored resume...")
                upload_input.set_input_files(abs_pdf_path)
                time.sleep(3)
            
            # Check for Questions
            questions = page.query_selector_all('div.ia-Questions-item, .css-17kv5j6')
            for q in questions:
                label = q.query_selector('label')
                question_text = label.inner_text() if label else ""
                if question_text:
                    logger.info(f"Answering question: {question_text}")
                    answer = engine.answer_question(question_text, jd_text)
                    
                    # Fill Input
                    input_field = q.query_selector('input[type="text"], textarea')
                    if input_field:
                        input_field.fill(answer)
                    
                    # Handle Radio/Select (simplistic: choose first if AI doesn't help)
                    # For radio buttons, we might need more logic
            
            # Click Continue / Submit
            continue_btn = page.query_selector('button:visible:has-text("Continue"), button:visible:has-text("Submit"), button:visible:has-text("Postuler")')
            if not continue_btn:
                # Look for any primary button
                continue_btn = page.query_selector('button.css-1py9unx, button[type="submit"]')

            if continue_btn:
                if "Submit your application" in continue_btn.inner_text() or "Postuler" in continue_btn.inner_text():
                    continue_btn.click()
                    time.sleep(5)
                    logger.info(f"Successfully applied to {job_url}")
                    break
                else:
                    continue_btn.click()
                    time.sleep(3)
            else:
                # If no button, maybe it's finished?
                if "application-submitted" in page.url or "confirmation" in page.url:
                    logger.info(f"Application confirmed for {job_url}")
                    break
                time.sleep(2)
        
        # Cleanup
        if os.path.exists(abs_pdf_path):
            os.remove(abs_pdf_path)
        
        page.close()
        return True

    except Exception as e:
        logger.error(f"Error applying to {job_url}: {e}")
        page.close()
        return False

def main():
    logger = setup_logger()
    with sync_playwright() as p:
        # Launch Chrome with your actual profile
        browser_context = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            executable_path=CHROME_PATH,
            headless=False,
            args=[f"--profile-directory={PROFILE_NAME}", "--no-sandbox"],
            ignore_default_args=["--enable-automation"]
        )
        
        page = browser_context.new_page()
        page.goto("https://" + language + ".indeed.com")
        
        # Give a moment to load
        time.sleep(5)
        
        search_config = config.get("search", {})
        base_url = search_config.get("base_url", "")
        
        print(f"Starting job search in Chrome: {base_url}")
        page.goto(base_url)
        time.sleep(5)
        
        links = collect_indeed_apply_links(page, language)
        print(f"Found {len(links)} jobs to apply to.")
        
        for link in links:
            print(f"Processing: {link}")
            apply_to_job(browser_context, link, logger)
            time.sleep(10)

if __name__ == "__main__":
    main()
