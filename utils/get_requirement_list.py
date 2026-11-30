from bs4 import BeautifulSoup
from utils.utils import skill_extraction, extract_section
from typing import List, Tuple
import re
from typings.main import OtherJobDetails

def get_ln_requirement_list(page_source, title_text)-> Tuple[List[str], List[str], OtherJobDetails]:
    soup = BeautifulSoup(page_source, "html.parser")    
    criteria = soup.select("li.description__job-criteria-item")
    seniority = None
    employment_type = None
    for item in criteria:
        label = item.find("h3")
        if label and label.get_text(strip=True) == "Seniority level":
            value = item.select_one(".description__job-criteria-text")
            if value:
                seniority = None if value.get_text(strip=True) == "Not Applicable" else value.get_text(strip=True)
        elif label and label.get_text(strip=True) == "Employment type":
            value = item.select_one(".description__job-criteria-text")
            if value:
                employment_type = None if value.get_text(strip=True) == "Not Applicable" else value.get_text(strip=True)
    job_description = soup.select_one("div.show-more-less-html__markup")
    if not job_description:
        return [], [], { "work_setup": None, "yoe": None, "seniority": None, "employment_type": None, }
    text = job_description.get_text(" ", strip=True).lower()
    # normalize
    text = (text.replace("–", "-").replace("—", "-"))

    if "hybrid" in text:
        work_setup = "Hybrid"
    elif "remote" in text:
        work_setup = "Remote"
    elif "on-site" in text or "onsite" in text:
        work_setup = "On-site"
    else:
        work_setup = None

    match = re.search(
        r'(\d+)(?:\s*-\s*\d+)?\s*(?:years?|yrs?)',
        text,
        re.IGNORECASE
    )
    years_experience = int(match.group(1)) if match else None
    if not job_description:
        return [], [], { "work_setup": None, "yoe": None, "seniority": None, "employment_type": None, }
    descriptions = extract_section(job_description)
    other_job_details = {
        "work_setup": work_setup,
        "yoe": years_experience,
        "seniority": seniority,
        "employment_type": employment_type,
    }
    extraction_list = [title_text] + descriptions
    skills = skill_extraction("\n".join(extraction_list))
    
    return skills, descriptions, other_job_details

def get_jt_requirement_list(page_source, title_text) -> Tuple[List[str], List[str]]:
    soup = BeautifulSoup(page_source, "html.parser")
    job_description = soup.select_one('div[data-automation="jobAdDetails"]')
    if not job_description:
        return [], []
    descriptions = extract_section(job_description)
    extraction_list = [title_text] + descriptions
    skills = skill_extraction("\n".join(extraction_list))

    return skills, descriptions

