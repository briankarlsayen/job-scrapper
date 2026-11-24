import os
import sys
sys.path.append(os.path.abspath("."))

from utils.get_job_card import get_job_card_linkedin, get_job_card_jobstreet
from config import BASE_DIR
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import json
from utils.utils import create_json_file
from utils.webdriver_config import webdriver_config


# def test_linkedin_job_card():
#     html_page = "test/sample_data/html_files/ln_page.html"
#     job_card_file = "test/sample_data/json_files/ln_card.json"

#     driver = webdriver_config()
#     dir_path = BASE_DIR / html_page
#     driver.get(f"file://{dir_path}")
#     wait = WebDriverWait(driver, 30)
#     job_cards = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "ul.jobs-search__results-list li")))
#     job_list = []
#     # for jobs in range(5):
#     #     details = get_job_card_linkedin(job_cards[jobs])
#     #     job_list.append(details)
#     for jobs in job_cards:
#         details = get_job_card_linkedin(jobs)
#         job_list.append(details)

#     driver.quit()

#     with open(job_card_file, encoding="utf-8") as f:
#         job_card = json.load(f)

#     assert job_card == job_list

# def test_jobstreet_job_card():
#     html_page = "test/sample_data/html_files/jt_page.html"
#     job_card_file = "test/sample_data/json_files/jt_card.json"

#     driver = webdriver_config()
#     dir_path = BASE_DIR / html_page
#     driver.get(f"file://{dir_path}")
#     wait = WebDriverWait(driver, 30)
#     job_cards = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "article")))
#     job_list = []
#     for job in job_cards:
#         details = get_job_card_jobstreet(job)
#         job_list.append(details)

#     # create_json_file(job_list, "jobstreet_job_card")
#     driver.quit()

#     with open(job_card_file, encoding="utf-8") as f:
#         job_card = json.load(f)

#     assert job_card == job_list
