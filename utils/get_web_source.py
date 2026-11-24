from config import BASE_DIR
from pathlib import Path

def get_web_source(driver, page_name="sample_page"):
    dir_path = BASE_DIR / "test/sample_data/html_files"
    Path(dir_path).mkdir(parents=True, exist_ok=True)
    log_file = Path(dir_path) / f"{page_name}.html"

    with open(log_file, "w", encoding="utf-8") as f:
        f.write(driver.page_source)