import os
from datetime import date
import pandas as pd
import subprocess
import time
from utils.ranking import rank_jobs_by_skills
from migration import migrate
from utils.utils import log_json
import sys
from pathlib import Path
from utils.scrap_old_logs import scrap_old_logs
from config import INPUT_SKILLS
import shutil
from utils.get_env import get_env


today = date.today()
formatted_date = today.strftime("%Y_%m_%d")
log_file_path=Path(__file__).resolve().parent
log_main_file_path = "logs/main"
ss_folder_path = "screenshots"
folder_path = f"datas/{formatted_date}"
jobs_csv_file_path = f"{folder_path}/jobs.csv"
archive_folder_path = f"datas/archive/{formatted_date}"
scraper_folder_path = "scrapers"

# scraper_scripts = [f"{scraper_folder_path}/jobstreet_handler.py"]
scraper_scripts = [f"{scraper_folder_path}/linkedin_handler.py", f"{scraper_folder_path}/jobstreet_handler.py"]

def folder_init():
    os.makedirs(log_main_file_path, exist_ok=True)
    os.makedirs(ss_folder_path, exist_ok=True)

def archive_old_data():
    if(os.path.exists(folder_path)):
        os.makedirs("datas/archive", exist_ok=True)
        if os.path.exists(archive_folder_path):
            shutil.rmtree(archive_folder_path)
        shutil.move(folder_path, archive_folder_path)
        print(f"Successfully archived {folder_path} to {archive_folder_path}")
    else:
        os.makedirs(folder_path, exist_ok=True)
        os.chmod(folder_path, 0o775)
        print(f"Source folder does not exist: {folder_path}")

def process_script() -> bool:
    CONFIG = get_env()
    is_processed = False
    for script in scraper_scripts:
        success = False
        error_message = "Retries Failed"
        for attempt in range(1, 4):  # try 3 times max
            log_json(log_dir='main', level='info', message=f"Running {script} | attempt {attempt}/3")
            try:
                subprocess.run(
                    ["python", script, "--env", CONFIG['env']],
                    check=True,
                    capture_output=True,
                    text=True
                )
                log_json(log_dir='main', level='info', message=f"Successfully run script: {script}")
                success = True
                is_processed = True
                break  # exit retry loop if success
            except subprocess.CalledProcessError as e:
                log_json(log_dir='main', level='warning', message=f"Failed attempt {attempt} for {script}, Error: ${e.stderr.strip()}")
                if e.stderr:
                    error_message = e.stderr.strip()
                time.sleep(1)  # optional delay before retry
        if not success:
            log_json(log_dir='main', level='error', message=f"Scraping Failed: {script}, {error_message}")
    return is_processed

def create_data_files():
    def merge_csv_files():
        files = []
        folder = Path(folder_path)
        exclude = {"jobs.csv", "ranked_jobs.csv"}
        for f in folder.glob("*.csv"):
            if f.name not in exclude:
                source = os.path.splitext(os.path.basename(f))[0]
                item = pd.read_csv(f, delimiter=";")
                item['source'] = source
                files.append(item)
                if len(item) < 1:
                    log_json(log_dir='main', level='error', message=f"No listing scraped on {source}")
                    continue
                log_json(log_dir='main', level="info", message=f"Source: {source} | Listings: {len(item)}")
        return files

    def merge_txt_files(output_file: str):
        folder = Path(folder_path)
        exclude = {"jobs.txt"}
        txt_files = [f for f in folder.glob("*.txt") if f.name not in exclude]

        with open(output_file, "w", encoding="utf-8") as out:
            for file in txt_files:
                with open(file, "r", encoding="utf-8") as f:
                    out.write(f.read())

    dfs = merge_csv_files()
    df = pd.concat(dfs, ignore_index=True)
    df.to_csv(f"{folder_path}/jobs.csv",  sep=';', index=False) # CREATE jobs.csv file
    log_json(log_dir='main', level='info', message=f"Successfully scraped {len(df)} listings")

    # CREATE ranked_jobs.csv file
    ranked_skill = rank_jobs_by_skills(df=df, input_skills=INPUT_SKILLS)
    updated_df = pd.DataFrame(ranked_skill)
    updated_df.to_csv(f"{folder_path}/ranked_jobs.csv", sep=';', index=False)

    # CREATE jobs.txt
    merge_txt_files(output_file=f"{folder_path}/jobs.txt")

def save_to_db():
    try: 
        migrate(file=f"{folder_path}/jobs.csv")
    except:
        log_json(log_dir='main', level='error', message=f"Unable to save to database")

def delete_files():
    save_list = ["jobs.csv", "ranked_jobs.csv", "jobs.txt"]
    folder = folder_path
    if not os.path.exists(folder):
        return
    for filename in os.listdir(folder):
        file_path = os.path.join(folder, filename)
        if filename not in save_list:
            if os.path.isfile(file_path):
                os.remove(file_path)

def main():
    folder_init()
    archive_old_data()
    if not process_script():
        sys.exit(1)

    log_json(log_dir='main', level='info', message='Merging scraped data')
    create_data_files()
    save_to_db()
    delete_files()
    scrap_old_logs()
    log_json(log_dir='main', level='info', message='Done processing')

main()

