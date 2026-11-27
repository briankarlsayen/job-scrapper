import time, random, os, sys

sys.path.append(os.path.abspath("."))

from datetime import datetime, date
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from utils.utils import save_screenshot, log_json, create_job_folder
from selenium.common.exceptions import TimeoutException, WebDriverException
from constants.constant import SEPARATOR
from utils.webdriver_config import webdriver_config
from utils.get_env import get_env
from utils.get_job_card import get_job_card_jobstreet
from utils.get_requirement_list import get_jt_requirement_list
from utils.create_test_file import create_html_test_file

LOG_DIR = 'jobstreet'
BASE_URL = "https://ph.jobstreet.com/web-developer-jobs?daterange=1&pos=1&salaryrange=70000-&salarytype=monthly&workarrangement=2%2C3&page="
CONFIG, _ = get_env()
PAGE_LIMIT = 10
separator = SEPARATOR
wait_time = 30
page_item_count = 25
today = date.today()
formatted_date = today.strftime("%Y_%m_%d")
driver = webdriver_config(CONFIG['show_browser'])

log_json(log_dir=LOG_DIR, level='info', message=f"Start")

def open_browser(driver, reload, url):
    try:
        log_json(log_dir=LOG_DIR, level='info', message="Accessing website")
        driver.get(url)
    except TimeoutException as e:
        if reload == False:
            process_job_scrape(driver, reload=True)
        message = str(e).split("\n")[0]
        raise Exception(f"TimeoutException: {message}")
    except WebDriverException as e:
        message = str(e).split("\n")[0]
        raise Exception(f"WebDriverException: {message}")
    except Exception as e:
        message = str(e).split("\n")[0]
        raise Exception(f"UnexpectedError: {message}")

def safe_find_element(parent, by: By, value: str):
    try:
        return parent.find_element(by, value)
    # except NoSuchElementException:
    except:
        return None

def get_job_cards(wait):
    try:
        return wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "article")))
    except Exception as e:
        print(f'Failed to get job cards:', e)
        return []

def process_job_cards(job_cards, jobs, job_requirement_list, duplicates, no_jd, failed_job_click, seen_links):   
    for job in job_cards:
        time.sleep(1)
        job_card_details = get_job_card_jobstreet(job)
        if job_card_details['raw_link'] in seen_links:
            duplicates +=1
            continue  # Skip duplicate
        seen_links.add(job_card_details['raw_link'])

        job.click()
        time.sleep(random.uniform(4.5, 6.5))

        required_skills, requirement_list = get_jt_requirement_list(driver.page_source, job_card_details['title_text'])
        if not required_skills:
            no_jd += 1
            log_json(log_dir=LOG_DIR, level='error', message=f"Error in getting job description for {job_card_details['company_text']}-{job_card_details['title_text']}")
            continue
        
        # create_html_test_file(driver, job_card_details, "Developer") # * FOR creating HTML test file

        job_requirement_list.extend(
            ["Title: " + job_card_details['title_text'] if job_card_details['title_text'] else "N/A", 
            "Company: " + job_card_details['company_text'] if job_card_details['company_text'] else "N/A", 
            "Link: " + job_card_details['raw_link'] if job_card_details['raw_link'] else "N/A", 
            "Requirements:"])
        job_requirement_list.extend(requirement_list)
        # <---------- SKILLS section
        job_requirement_list.extend(['Skills:'])
        if len(required_skills):
            job_requirement_list.extend([",".join(required_skills)]) 
        # -------------------------->
        job_requirement_list.append(separator)

        if job_card_details['raw_link']:
            if not job_card_details['raw_link'].startswith('https://ph.jobstreet.com'):
                job_card_details['raw_link'] =  "https://ph.jobstreet.com" + job_card_details['raw_link']

        jobs.append({
            "title": job_card_details['title_text'] if job_card_details['title_text'] else "N/A",
            "company": job_card_details['company_text'] if job_card_details['company_text'] else "N/A",
            "location": job_card_details['location_text'] if job_card_details['location_text'] else "N/A",
            "required_skills": ",".join(required_skills) if len(required_skills) else "N/A",
            "date_posted": job_card_details['date_text'] if job_card_details['date_text'] else "N/A",
            "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "job_link": job_card_details['raw_link'] if job_card_details['raw_link'] else "N/A",
        })

    return job_cards, jobs, job_requirement_list, duplicates, no_jd, failed_job_click, seen_links
    
def process_job_scrape(driver, reload=False):
    page = 1
    jobs = []
    job_requirement_list = []
    duplicates = 0
    no_jd = 0
    failed_job_click = 0
    seen_links = set()
    job_cards_len = 0

    while True:
        url = f"{BASE_URL}{page}"
        open_browser(driver, reload, url)
        wait = WebDriverWait(driver, wait_time)


        if CONFIG["env"] == "dev":
            job_cards = get_job_cards(wait)[0:CONFIG["job_limit"]]
        else:
            job_cards = get_job_cards(wait)

        if not job_cards:
            if len(jobs) == 0:
                raise Exception(f'Failed to get job cards')
            break

        job_cards_len += len(job_cards)

        log_json(log_dir=LOG_DIR, level='info', message=f'Scrapped job list of {len(job_cards)}')
        job_cards, jobs, job_requirement_list, duplicates, no_jd, failed_job_click, seen_links = process_job_cards(job_cards, jobs, job_requirement_list, duplicates, no_jd, failed_job_click, seen_links)

        if CONFIG["limit_jobs"]:
            break
        page += 1
        
        if duplicates >= 5:
            break
    
        if page >= PAGE_LIMIT:
            break

    log_json(log_dir=LOG_DIR, level='info', message=f'Scrapped job list of {len(job_cards)}')
    return False, job_cards_len, jobs, job_requirement_list, duplicates, no_jd, failed_job_click

def main():
    is_error = False
    retry = True
    jobs = []

    while retry:
        try:
            retry, scraped_job_len, jobs, job_requirement_list, duplicates, no_jd, failed_job_click = process_job_scrape(driver, reload=False)
        except Exception as e:
            save_screenshot(driver)
            is_error = True
            retry = False
            log_json(log_dir=LOG_DIR, level='error', message=f'Error in scraping: {e}')

    if len(jobs) == 0:
        if is_error:
            driver.quit()
            sys.exit(2)
            log_json(log_dir=LOG_DIR, level='error', message="Processing stop")

        driver.quit()

    create_job_folder(folder_name=formatted_date, file_name="jobstreet", text_content="\n".join(job_requirement_list), csv_content=jobs)
    log_json(log_dir=LOG_DIR, level='info', message=f'Processed {len(jobs)} out of {scraped_job_len} jobs')
    log_json(log_dir=LOG_DIR, level='info', message=f'Duplicates: {duplicates} | Unprocessed: {failed_job_click} | No job description: {no_jd}')

main()
