import time, random, os, sys

sys.path.append(os.path.abspath("."))

from datetime import datetime, date
from constants.constant import SEPARATOR
from utils.utils import save_screenshot, log_json, create_job_folder, format_time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException, ElementClickInterceptedException, ElementNotInteractableException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException
from rich.progress import (
    Progress,
    BarColumn,
    TextColumn,
    SpinnerColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)
from utils.get_requirement_list import get_ln_requirement_list
from utils.get_job_card import get_job_card_linkedin
from utils.get_env import get_env
from utils.webdriver_config import webdriver_config
from utils.get_elements import safe_find_element, safe_find_elements
from utils.create_test_file import create_html_test_file

LOG_DIR = 'linkedin'
BASE_URL = f"https://www.linkedin.com/jobs/search?keywords=Software%20Engineer&location=Philippines&geoId=103121230&f_TPR=r86400&f_WT=3%2C2&position=1"
CONFIG, _ = get_env()
separator = SEPARATOR
wait_time = 30
today = date.today()
formatted_date = today.strftime("%Y_%m_%d")
driver = webdriver_config(CONFIG['show_browser'])

log_json(log_dir=LOG_DIR, level='info', message=f"Start")
    
def is_loading_shown(driver) -> bool:
    loader_element = safe_find_element(driver, By.CSS_SELECTOR, ".loader.loader--show")
    if not loader_element:
        return False
    if loader_element.is_displayed():
        return True
    return False

def is_viewed_all_shown(driver) -> bool:
    viewed_all_element = safe_find_element(driver, By.CLASS_NAME, "see-more-jobs__viewed-all")
    if not viewed_all_element:
        return False
    if viewed_all_element.is_displayed():
        return True
    return False

def is_see_more_jobs_button_shown(driver) -> bool:
    viewed_all_element = safe_find_element(driver, By.CLASS_NAME, "infinite-scroller__show-more-button")
    if not viewed_all_element:
        return False
    if viewed_all_element.is_displayed():
        return True
    return False

def is_all_jobs_viewed(driver) -> bool:
    elements = safe_find_elements(driver, By.XPATH, "//*[contains(text(), \"You've viewed all jobs\")]")

    return any(
        driver.execute_script("""
            const rect = arguments[0].getBoundingClientRect();
            return rect.top < window.innerHeight && rect.bottom > 0;
        """, element)
        for element in elements
    )

# def is_all_jobs_viewed(driver) -> bool:
    # return False

    viewed_all_element = safe_find_element(driver, By.XPATH, "//p[contains(text(), \"You've viewed all jobs\")]")
    return viewed_all_element.is_displayed() if viewed_all_element else False

    viewed_all_element = safe_find_element(driver, By.CLASS_NAME, "see-more-jobs__viewed-all")
    if not viewed_all_element:
        print('ola')
        return False
    if viewed_all_element.is_displayed():
        print('oley')
        return True
    return False


def safe_click(element, retries=3, delay=2):
    for _ in range(retries):
        try:
            element.click()
            return True
        except (ElementClickInterceptedException, ElementNotInteractableException):
            ActionChains(driver).send_keys(Keys.ESCAPE).perform() # simple remove modal
            time.sleep(delay)
        except NoSuchElementException:
            return False
    log_json(log_dir=LOG_DIR, level='warning', message="Failed to click element after retries")
    return False

def is_close_modal_shown(driver):
    wait = WebDriverWait(driver, wait_time)
    modal_container = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.top-level-modal-container"))
    )
    overlay = safe_find_element(modal_container, By.CSS_SELECTOR, "div.modal__overlay")
    if not overlay:
        return False
    if overlay.is_displayed():
        return True
    return False

def close_modal(driver) -> bool:
    ActionChains(driver).send_keys(Keys.ESCAPE).perform()
    retry_count = 10
    retry_failed = False
    found_modal = False
    while True:
        try:
            wait = WebDriverWait(driver, wait_time)
            modal_container = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.top-level-modal-container"))
            )
            overlay = safe_find_element(modal_container, By.CSS_SELECTOR, "div.modal__overlay")
            if overlay:
                found_modal = True
            else:
                break
            close_button = overlay.find_element(By.XPATH, "//button[contains(@class, 'modal__dismiss')]")
            driver.execute_script("arguments[0].click();", close_button)
            if retry_count <=0:
                retry_failed = True
                break
            retry_count -= 1
            log_json(log_dir=LOG_DIR, level='warning', message=f"Retries failed count: {retry_count}")
            time.sleep(3)
        except Exception as e:
            log_json(log_dir=LOG_DIR, level='warning', message=f"No modal or not clickable, {e}")
    if retry_failed:
        log_json(log_dir=LOG_DIR, level='warning', message="Retries failed, unable to close modal")
        return False
    else:
        if found_modal: 
            log_json(log_dir=LOG_DIR, level='warning', message="Succesfully closed modal")
        return True

def load_all_jobs(driver):
    found_end = CONFIG['limit_jobs']
    loading_shown = False
    loading_retry = 3
    success = False
    close_modal_shown = False

    while True:
        if not close_modal(driver):
            success = False
            break

        close_modal_shown = False
        if is_see_more_jobs_button_shown(driver) or is_all_jobs_viewed(driver):
            success = True
            break

        if loading_shown:
            if loading_retry <= 0:
                found_end = True
                break
            elif is_loading_shown(driver):
                loading_retry -= 1
            else:
                loading_retry = 3
                loading_shown = False
            time.sleep(2)

        for _ in range(10):
            time.sleep(1)
            print('Start scrolling')
            if found_end or loading_shown or close_modal_shown:
                break
            for _ in range(30):
                print('Scrolling...')
                driver.execute_script("window.scrollBy(0, 500);")
                time.sleep(random.uniform(0.5, 1.5))
                if is_close_modal_shown(driver):
                    close_modal_shown = True
                    break
                elif is_see_more_jobs_button_shown(driver):
                    print('Found see more jobs button')
                    found_end = True
                    time.sleep(30) # wait for loading to stop
                    break
                elif is_all_jobs_viewed(driver):
                    print("You've viewed all jobs for this search")
                    found_end = True
                    break
                elif is_loading_shown(driver):
                    loading_shown = True
                    print('Found loading')
                    time.sleep(5) # wait for loading to stop
                    break

                loading_shown = False
                loading_retry = 3
            time.sleep(2)

        if found_end:
            success = True
            break
    
    return success

def open_browser(driver, reload, url):
    try:
        log_json(log_dir=LOG_DIR, level='info', message="Accessing website")
        driver.get(url)
    except TimeoutException as e:
        if reload == False:
            # driver.refresh()
            process_job_scrape(driver, reload=True)
        message = str(e).split("\n")[0]
        raise Exception(f"TimeoutException: {message}")
    except WebDriverException as e:
        message = str(e).split("\n")[0]
        raise Exception(f"WebDriverException: {message}")
    except Exception as e:
        message = str(e).split("\n")[0]
        raise Exception(f"UnexpectedError: {message}")

def get_job_cards(wait):
    try:
        return wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "ul.jobs-search__results-list li")))
    except Exception as e:
        raise Exception('Failed to get job cards')

def open_job_card(driver, job, retry=False) -> bool:
    is_success = safe_click(job)
    time.sleep(3)
    if is_success:
        return True
    elif not is_success and retry == False:
        is_modal_closed = close_modal(driver)
        if is_modal_closed:
            open_job_card(driver, job, retry=True)
        return False
    return False
        

def process_job_cards(job_cards):
    job_requirement_list = []
    jobs = []
    duplicates = 0
    no_jd = 0
    failed_job_click = 0
    retry = False

    seen_links = set()

    with Progress(
        SpinnerColumn(),
        TextColumn("[cyan]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
    ) as progress:
        task = progress.add_task("Scraping...", total=len(job_cards))

        start_time = time.time()
        eta_logged = False

        for job in job_cards:
            time.sleep(random.uniform(0.5, 1.5))
            job_card_details = get_job_card_linkedin(job)
            if not job_card_details['title_text']:
                no_jd += 1
                continue

            if job_card_details['raw_link'] in seen_links:
                duplicates +=1
                progress.advance(task)
                continue  # Skip duplicate
            seen_links.add(job_card_details['raw_link'])

            is_opened = open_job_card(driver, job)
            if not is_opened:
                if failed_job_click >= 3:
                    retry = False if len(jobs) > 0 else True
                    break
                save_screenshot(driver)
                progress.advance(task)
                failed_job_click += 1
                continue
            time.sleep(random.uniform(4.5, 6.5))

            current_url = driver.current_url
            if "/jobs/view/" in current_url:
                driver.back()  # go back to previous results page
                time.sleep(2)  # wait to reload results page
                retry = False if len(jobs) > 0 else True
                log_json(log_dir=LOG_DIR, level='warning', message=f"Redirection link details {job_card_details['title_text']} - {job_card_details['raw_link']}")
                break

            # log_json(log_dir=LOG_DIR, level='info', message=f"Getting job description for {job_card_details['company_text']}-{job_card_details['title_text']}")
            required_skills, requirement_list, _ = get_ln_requirement_list(driver.page_source, job_card_details['title_text'])
            if not required_skills:
                no_jd += 1
                progress.advance(task)
                log_json(log_dir=LOG_DIR, level='error', message=f"Error in getting job description for {job_card_details['company_text']}-{job_card_details['title_text']}")
                continue

            
            # create_html_test_file(driver, job_card_details) # * FOR creating HTML test file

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

            jobs.append({
                "title": job_card_details['title_text'] if job_card_details['title_text'] else "N/A",
                "company": job_card_details['company_text'] if job_card_details['company_text'] else "N/A",
                "location": job_card_details['location_text'] if job_card_details['location_text'] else "N/A",
                "required_skills": ",".join(required_skills) if len(required_skills) else "N/A",
                "date_posted": job_card_details['date_text'] if job_card_details['date_text'] else "N/A",
                "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "job_link": job_card_details['raw_link'] if job_card_details['raw_link'] else "N/A",
            })

            progress.advance(task)
            if not eta_logged and progress.tasks[0].completed >= 1:
                total_items = len(job_cards)
                elapsed_first = time.time() - start_time
                estimated_total_time = elapsed_first * len(job_cards)
                log_json(log_dir=LOG_DIR, level='info', message=f"Estimated total time: {format_time(estimated_total_time)} | "
                    f"Total tasks: {total_items} | "
                    f"Estimated time per task: {format_time(elapsed_first)}")

                eta_logged = True
    return retry, jobs, job_requirement_list, duplicates, no_jd, failed_job_click

def is_page_redirected(driver, correct_url):
    webpage_url = driver.current_url
    log_json(log_dir=LOG_DIR, level='warn', message=f"Url is {webpage_url}")
    if not correct_url in webpage_url:
        raise Exception(f"Page redirected: {webpage_url}")

def process_job_scrape(driver, reload=False):
    retry = False
    jobs = []
    job_requirement_list = []
    duplicates = 0
    no_jd = 0
    failed_job_click = 0

    if len(jobs) > 0:
        return False, len(jobs)

    open_browser(driver, reload, BASE_URL)
    wait = WebDriverWait(driver, wait_time)
    time.sleep(5)


    # redirected_page = check_if_redirected(driver, "jobs/search")
    # if redirected_page:
    #     log_json(log_dir=LOG_DIR, level='info', message=f"Page redirected to {redirected_page}")
    #     return False, 0, jobs, job_requirement_list, duplicates, no_jd, failed_job_click
    is_page_redirected(driver, "jobs/search")


    log_json(log_dir=LOG_DIR, level='info', message="Loading all jobs")
    success = load_all_jobs(driver) 
    if not success:
        log_json(log_dir=LOG_DIR, level='info', message="Processing partial jobs")

    if CONFIG["env"] == "dev":
        job_cards = get_job_cards(wait)[0:CONFIG["job_limit"]]
    else: 
        job_cards = get_job_cards(wait)
        
    log_json(log_dir=LOG_DIR, level='info', message=f'Scrapped job list of {len(job_cards)}')
    retry, jobs, job_requirement_list, duplicates, no_jd, failed_job_click = process_job_cards(job_cards) 
       
    return retry, len(job_cards), jobs, job_requirement_list, duplicates, no_jd, failed_job_click

def main():   
    is_error = False
    retry = True
    jobs = []

    while retry:
        try:
            retry, scraped_job_len, jobs, job_requirement_list, duplicates, no_jd, failed_job_click = process_job_scrape(driver, reload=False)
        except Exception as e:
            is_error = True
            retry = False
            save_screenshot(driver)
            log_json(log_dir=LOG_DIR, level='error', message=f'Error in scraping: {e}')

    if len(jobs) == 0:
        if is_error:
            driver.quit()
            sys.exit(2)
            log_json(log_dir=LOG_DIR, level='error', message="Processing stop")

        driver.quit()

    create_job_folder(folder_name=formatted_date, file_name="linkedin", text_content="\n".join(job_requirement_list), csv_content=jobs)
    log_json(log_dir=LOG_DIR, level='info', message=f'Processed {len(jobs)} out of {scraped_job_len} jobs')
    log_json(log_dir=LOG_DIR, level='info', message=f'Duplicates: {duplicates} | Unprocessed: {failed_job_click} | No job description: {no_jd}')

main()

