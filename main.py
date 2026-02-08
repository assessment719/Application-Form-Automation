import json
import os
from playwright.sync_api import sync_playwright
from executor import execute_action, login
from reporter import Reporter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FORM_PATH = f"file://{os.path.join(BASE_DIR, 'demo_form.html')}"

with open("form.json") as f:
    data = json.load(f)

reporter = Reporter()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    page.goto(FORM_PATH)

    # ✅ LOGIN
    login(page, "student@university.edu", "SecurePass123")

    # ✅ Execute JSON actions
    for step in data["steps"]:
        for action in step["actions"]:
            execute_action(page, step["stepName"], action, reporter)

    # ✅ Go to last step and submit
    page.locator("#submitBtn").click()
    page.wait_for_selector("#confirmationPopup.active")

    reporter.save()
    input("Done. Press Enter to close...")
    browser.close()