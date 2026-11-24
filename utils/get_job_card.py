
from selenium.common.exceptions import NoSuchElementException, NoSuchElementException
from selenium.webdriver.common.by import By

def safe_find_element(parent, by: By, value: str):
    try:
        return parent.find_element(by, value)
    except NoSuchElementException:
        return None
    
def safe_find_elements(parent, by: By, value: str):
    try:
        return parent.find_elements(by, value)
    except NoSuchElementException:
        return None

def get_job_card_linkedin(job):
    title_tag = safe_find_element(job, By.CSS_SELECTOR, "h3.base-search-card__title")
    title_text = title_tag.text.strip() if title_tag else None
    link_tag = safe_find_element(job, By.CSS_SELECTOR, "a.base-card__full-link")
    job_link = link_tag.get_attribute("href") if link_tag else None
    raw_link = job_link.split("?position")[0] if job_link else None
    company_tag = safe_find_element(job, By.CSS_SELECTOR, "h4.base-search-card__subtitle")
    company_text = company_tag.text.strip() if company_tag else None
    location_tag = safe_find_element(job, By.CSS_SELECTOR, "span.job-search-card__location")
    location_text = location_tag.text.strip() if location_tag else None
    date_tag = safe_find_element(job, By.CSS_SELECTOR, "time.job-search-card__listdate--new")
    date_text = date_tag.text.strip() if date_tag else None

    criteria = job.find_elements(By.CSS_SELECTOR, "li.description__job-criteria-item")

    # criteria = safe_find_elements(job, By.CSS_SELECTOR, "li.description__job-criteria-item")
    seniority_text = None
    employment_type_text = None
    for item in criteria:
        label = item.find_element(By.TAG_NAME, "h3").text.strip()

        if label == "Seniority level":
            seniority_tag = safe_find_element(job, By.CSS_SELECTOR, "span.description__job-criteria-text")
            seniority_text = seniority_tag.text.strip() if date_tag else None
        if label == "Employment type":
            employment_type_tag = safe_find_element(job, By.CSS_SELECTOR, "span.description__job-criteria-text")
            employment_type_text = employment_type_tag.text.strip() if date_tag else None

    # text before Employment type
    employment_type = "description__job-criteria-text description__job-criteria-text--criteria"
    # text before Seniority level
    seniority_level = "description__job-criteria-text description__job-criteria-text--criteria"

    job_card_details = {
        "title_text": title_text, 
        "raw_link": raw_link, 
        "company_text": company_text, 
        "location_text": location_text, 
        "date_text": date_text,
        # "seniority": seniority_text,
        # "employment_type": employment_type_text
    }

    return job_card_details

def get_job_card_jobstreet(job):
    title_tag = safe_find_element(job, By.CSS_SELECTOR, "a[data-automation=jobTitle]")
    # check if it redirected

    # if not title_tag: # does this fail? FOR CHECKING
    #     print(f'Current  url: {driver.current_url}')
    #     save_screenshot(driver)
    #     failed_job_click += 1
    #     continue

    title_text = title_tag.text.strip() if title_tag else None
    raw_link = title_tag.get_attribute("href") if title_tag else None
    company_tag = safe_find_element(job, By.CSS_SELECTOR, "a[data-automation=jobCompany]")
    company_text = company_tag.text.strip() if company_tag else None
    location_tag = safe_find_element(job, By.CSS_SELECTOR, "span[data-automation=jobLocation]")
    location_text = location_tag.text.strip() if location_tag else None
    date_tag = safe_find_element(job, By.CSS_SELECTOR, "div[data-automation=jobListingDate]")
    date_text = date_tag.text.strip() if date_tag else None

    job_card_details = {
        "title_text": title_text, 
        "raw_link": raw_link, 
        "company_text": company_text, 
        "location_text": location_text, 
        "date_text": date_text,
    }

    return job_card_details