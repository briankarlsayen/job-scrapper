from typing import List, Literal
import spacy
from spacy.matcher import PhraseMatcher
import json
import re
from pathlib import Path
import sys
from datetime import datetime
import os
from config import BASE_DIR, SHOW_LOGS, SEND_LOGS
from utils.telegram_bot import send_bot_message
from constants.constant import BULLET_CHARS
import pandas as pd
from utils.get_env import get_env

CONFIG = get_env()

def separate_pascal_case(paragraph: str, exclude_words: list[str]) -> str:
    excluded = {word.lower() for word in exclude_words}
    def process_word(match):
        word = match.group()
        if word.lower() in excluded:
            return word
        word = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', word)
        word = re.sub(r'(?<=[A-Z])(?=[A-Z][a-z])', ' ', word)
        return word
    return re.sub(r'\b\w+\b', process_word, paragraph)


def add_space_around_slash(text: str) -> str:
    return re.sub(r"\s*/\s*", " / ", text)

def insert_spaces_with_skills(text: str, skills: List[str]) -> str:
    fixed = text
    for skill in sorted(skills, key=len, reverse=True):  # longest first
        if len(skill) < 6:  # skip very short skills
            continue
        pattern = re.compile(re.escape(skill), re.IGNORECASE)
        fixed = pattern.sub(f" {skill} ", fixed)
    return " ".join(fixed.split())  # normalize spaces

def save_to_textfile(filename: str, content: str, mode: str = "w") -> None:
    try:
        with open(filename, mode, encoding="utf-8") as f:
            f.write(content + "\n")
        print(f"✅ Saved content to {filename}")
    except Exception as e:
        print(f"❌ Error saving file {filename}: {e}")

def skill_extraction(content: str) -> List[str]:
    with open("./constants/skills.json", "r") as f:
        skills_dict = json.load(f)
    with open("./constants/normalize_skills.json", "r") as f:
        normalize_skills_dict = json.load(f)
        
    skills = [skill for category in skills_dict.values() for skill in category]

    cleaned_content = add_space_around_slash(content)
    cleaned_content = separate_pascal_case(cleaned_content, skills)
    cleaned_content = insert_spaces_with_skills(cleaned_content, skills)

    nlp = spacy.load("en_core_web_sm")
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    valid_skills = [s for s in skills]
    patterns = [nlp.make_doc(skill) for skill in valid_skills]
    matcher.add("SKILL", patterns)
    doc = nlp(cleaned_content)
    matches = matcher(doc)

    # prevent shorter skills from matching inside longer skills
    matches = sorted(matches, key=lambda x: (x[1], -(x[2] - x[1])))
    extracted_spans = []
    last_end = -1
    for _, start, end in matches:
        if start >= last_end:
            extracted_spans.append(doc[start:end])
            last_end = end
    
    extracted_texts = [span.text.strip() for span in extracted_spans]
    cleaned_skills = []    

    def validate_php(text: str) -> bool:
        if "salary" in text or "bonus" in text:
            return True
        
        pattern = r'[\$€£]?\d+(?:,\d{3})*(?:\.\d+)?(?:[KMkm])?\b'
        for raw in re.findall(pattern, text):
            s = raw.strip()

            # remove leading currency symbol if present
            if s and s[0] in "$€£":
                s = s[1:]

            # detect K/M suffix
            suffix = ''
            if s and s[-1].upper() in ("K", "M"):
                suffix = s[-1].upper()
                s = s[:-1]

            # remove commas and parse number (allow decimals)
            s_clean = s.replace(",", "")
            try:
                num = float(s_clean)
            except ValueError:
                continue

            # apply multiplier for K / M
            if suffix == "K":
                num *= 1_000
            elif suffix == "M":
                num *= 1_000_000

            if num > 100:
                return True

        return False
    
    for i, text in enumerate(extracted_texts):
        span = extracted_spans[i]
        # 1. Skip "C" if it's part of Vitamin C, scalability, etc.
        if text == "C":
            sentence = span.sent.text.lower()
            if (span.start > 0 and doc[span.start-1].is_alpha) or (
                span.end < len(doc) and doc[span.end].is_alpha
            ):
                continue

        if text.upper() == "PHP":
            sentence = span.sent.text.lower()   # full sentence containing PHP
            if validate_php(sentence):
                continue  # skip if PHP is used in a salary/bonus context

        cleaned_skills.append(text)

    def normalize_array(values, mapping):
        # Build reverse lookup dict: synonym -> canonical
        reverse_map = {}
        for canonical, synonyms in mapping.items():
            reverse_map[canonical.lower()] = canonical  # include canonical itself
            for s in synonyms:
                reverse_map[s.lower()] = canonical       # point synonyms to canonical
        return [reverse_map.get(v.lower(), v) for v in values]
    
    lowercase_skills = [s.lower() for s in normalize_array(cleaned_skills, normalize_skills_dict)]

    return sorted(set(lowercase_skills))

def validate_job_title(title: str) -> bool:
    invalid_keywords = ["devops",  "servicenow", "qa", "quality assurance", "data", "solution", "shopify",  "salesforce", "japanese", "microsoft", "cloud", "automation", 
                   "SAP", "CRM", "game producer", "azure integration", "SEO specialist", "google ads", "web designer", "campaign executive",
                   "quality engineer", "infastructure", "system admin", "coordinator", "oracle", "administrator", "unity", "graphic designer", 
                   "security consultant", "marketing", "wordpress", "writer", "citrix"
                #    "ruby","java", ".net", "c#", "springboot", "laravel", "php",
                   ]
    if not title:
        return False
    for item in invalid_keywords:
        if item.lower() in title.lower():  # case-insensitive check
            return False
    return True

def log(message, file):
    with open(file, "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")


def detect_trigger_source():
    # Reboot cron job: using a flag passed in cron
    if "--reboot" in sys.argv:
        return "REBOOT"

    # Scheduled cron job (2pm)
    if "CRON" in os.getenv("PATH", "") or not os.isatty(0):
        return "CRON"

    # Otherwise, manual execution
    return "MANUAL"

def logger(log_message="", file_path=Path(__file__).parent):
    log_file = file_path / "logger.log"
    log(log_message, log_file)



def format_time(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}min"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}hr"

def save_screenshot(driver, folder="screenshots"):
    Path(folder).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{folder}/{timestamp}.png"
    driver.save_screenshot(filename)
    print(f"[DEBUG] Screenshot saved as: {filename}")

def safe_remove(file_path: str | None):
    if file_path and os.path.exists(file_path):
        os.remove(file_path)

def log_json(
    log_dir: Literal["main", "linkedin", "jobstreet"],
    message: str,
    level: Literal["info", "error", "warning"] = "info",
    **extra
):
    dir_path = BASE_DIR / "logs/main"
    send_logs = CONFIG["send_logs"]
    match log_dir:
        case "main":
            dir_path = BASE_DIR / "logs/main"
        case "linkedin":
            dir_path = BASE_DIR / "logs/linkedin"
        case "jobstreet":
            dir_path = BASE_DIR / "logs/jobstreet"

    Path(dir_path).mkdir(parents=True, exist_ok=True)

    today = datetime.now().strftime("%Y_%m_%d")
    log_file = Path(dir_path) / f"{today}.log"

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "level": level.upper(),
        "message": message,
        **extra
    }

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

    if send_logs and log_dir == 'main':
    # if send_logs and log_dir == 'main' and level == 'error':
        send_bot_message(message)
    
    if SHOW_LOGS:
        print(f"[{level.upper()}] {message}")

def extract_section(container) -> List[str]:
    if not container:
        return []
    results = set()

    elements = container.find_all(string=True)
    for el in elements:
        raw_text = el.get_text(strip=True)
        if raw_text and any(raw_text.startswith(b) for b in BULLET_CHARS):
            cleaned = raw_text.lstrip("".join(BULLET_CHARS)).replace("\xa0", " ")
            cleaned = " ".join(cleaned.split())  # normalize spaces
            if cleaned:
                results.add(cleaned)
    
    uls = container.find_all("ul")
    for ul in uls:
        lis = ul.find_all("li")
        for li in lis:
            text = li.get_text(" ", strip=True)
            if text:
                results.add(text)
    return list(results)

def create_job_folder(folder_name: str, file_name: str, text_content: str, csv_content: list):
    text_file_name = f"{file_name}.txt"
    csv_file_name = f"{file_name}.csv"
    folder_path =  os.path.join("datas", folder_name)
    os.makedirs(folder_path, exist_ok=True)

    # Force permission (rwxrwxr-x = 775)
    os.chmod(folder_path, 0o775)

    text_file_path = os.path.join(folder_path, text_file_name)
    csv_file_path = os.path.join(folder_path, csv_file_name)

    # create text file
    save_to_textfile(text_file_path, text_content)
    # create csv file
    df = pd.DataFrame(csv_content)
    df.to_csv(csv_file_path, sep=';', index=False)

def check_if_redirected(driver, correct_url) -> str | None:
    webpage_url = driver.current_url
    if not correct_url in webpage_url:
        return webpage_url
    return None
    

def create_json_file(data, file_name):
    with open(f"{file_name}.json", "w") as file:
        json.dump(data, file, indent=4)