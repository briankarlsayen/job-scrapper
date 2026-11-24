import sys
from utils.get_web_source import get_web_source
import time

def create_html_test_file(driver, job_card_details, job_title_text="Developer"):
    print(f'Processing {job_card_details["title_text"]}')
    print(f'Company - {job_card_details["company_text"]}')
    print(f'Link - {job_card_details["raw_link"]}')
    if job_title_text in job_card_details['title_text']:
        time.sleep(10)
        get_web_source(driver, job_card_details["company_text"]) # for creating html file
        print('Successfully created html file')
        sys.exit(1)