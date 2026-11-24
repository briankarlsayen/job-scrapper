from utils.get_requirement_list import get_ln_requirement_list, get_jt_requirement_list
import json

# LN TEST
def test_ln_bel_usa():
    with open("test/sample_data/html_files/ln_bel_usa.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/ln_bel_usa.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    result, _, _ = get_ln_requirement_list(html, job_title)
    assert result == requirements_test['skills']

def test_ln_co_dev():
    with open("test/sample_data/html_files/ln_co_dev.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/ln_co_dev.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    skills, _, _ = get_ln_requirement_list(html, job_title)
    assert skills == requirements_test['skills']

def test_ln_cruise_control_group():
    with open("test/sample_data/html_files/ln_cruise_control_group.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/ln_cruise_control_group.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    skills, _, _ = get_ln_requirement_list(html, job_title)
    assert skills == requirements_test['skills']

def test_ln_comrise():
    with open("test/sample_data/html_files/ln_comrise.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/ln_comrise.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    skills, _, _ = get_ln_requirement_list(html, job_title)
    assert skills == requirements_test['skills']

# JT TEST
def test_jt_arcanys():
    with open("test/sample_data/html_files/jt_arcanys.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/jt_arcanys.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    skills, _ = get_jt_requirement_list(html, job_title)
    assert skills == requirements_test['skills']

def test_jt_acp_group():
    with open("test/sample_data/html_files/jt_acp_group.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/jt_acp_group.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    skills, _ = get_jt_requirement_list(html, job_title)
    assert skills == requirements_test['skills']

def test_jt_satellite_office():
    with open("test/sample_data/html_files/jt_satellite_office.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/jt_satellite_office.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    skills, _ = get_jt_requirement_list(html, job_title)
    assert skills == requirements_test['skills']

def test_jt_visiontech_pte():
    with open("test/sample_data/html_files/jt_visiontech_pte.html", encoding="utf-8") as f:
        html = f.read()
    with open("test/sample_data/json_files/jt_visiontech_pte.json", encoding="utf-8") as f:
        requirements_test = json.load(f)

    job_title = requirements_test['job_title']
    skills, _ = get_jt_requirement_list(html, job_title)
    assert skills == requirements_test['skills']

