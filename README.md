# Job Scraper

### Functionalities

- scrape jobs from job boards daily(linkedin, jobstreet)
- show the jobs that I can apply to

### Install packages

- using requirements.txt

```
pip install -r requirements.txt
```

- or manually, with spacy matching

```
pip install pandas selenium sqlite3 spacy bs4
```

```
python -m spacy download en_core_web_sm
```

### Install chromedriver

- note: update "/usr/bin/chromedriver" to match chromedriver path

```
sudo apt update
sudo apt install chromium-browser chromium-chromedriver -y
```

### Run script

```
python main.py
```

- to run prod

```
python main.py --env prod
```

### Using python env

1. On terminal activate python env

```
source /[env folder name]/bin/activate
```

2. On VSCode click: alt + shift + p then search `Python: Select Interpreter` then find the env folder the click on the python3 file ex.( /[env folder/bin/python3])
3. Click the play button to run the application

### Using cron

- using cron, run every 1400

```
0 14 * * * /bin/bash -c "cd /[main folder path]/ && source [python env folder path]/bin/activate && python job_scheduler.py"
```

- handle missed jobs, run after 60 sec on startup

```
@reboot /bin/bash -c "sleep 60 && cd /[main folder path]/ && source [python env folder path]/bin/activate && python job_scheduler.py --triger reload --env prod"

```

### Running test script

- uses pytest library
- access your python env source
- run this to test with logs

```
pytest -s
```

-run this to elaborate errors

```
pytest -W error

```

### Testing

- when testing check the comments that has --- TESTING ---
