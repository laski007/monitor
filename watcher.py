import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime

def check_course(course_code):
    term = "202508"  # 2025 Fall学期，按需修改
    url = f"https://oscar.gatech.edu/pls/bprod/bwckschd.p_disp_listcrse?term_in={term}&crn_in={course_code}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
    except Exception as e:
        print(f"请求失败: {e}")
        return None

    soup = BeautifulSoup(resp.text, "html.parser")
    seat_tag = soup.find(string="Seats Available:")
    if seat_tag:
        seats_available = int(seat_tag.find_next("td").text.strip())
        return seats_available
    return None

def log_result(log_line):
    with open("history.log", "a", encoding="utf-8") as f:
        f.write(log_line + "\n")

if __name__ == "__main__":
    with open("config.json", "r", encoding="utf-8") as f:
        courses = json.load(f)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    vacancy_found = False

    for name, crn in courses.items():
        seats = check_course(crn)
        if seats is None:
            print(f"{now} - {name}({crn}): 请求失败或未找到座位信息")
            log_result(f"{now} - {name}({crn}): 请求失败或未找到座位信息")
            continue

        log_line = f"{now} - {name}({crn}): 空位 {seats}"
        print(log_line)
        log_result(log_line)

        if seats > 0:
            vacancy_found = True
            print(f"🎉 {name} 有 {seats} 个空位！快去抢课！")

    if vacancy_found:
        exit(1)  # 触发 GitHub Actions 邮件提醒
