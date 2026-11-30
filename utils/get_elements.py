from selenium.common.exceptions import NoSuchElementException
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