import json, os, time


class Reporter:
    def __init__(self):
        self.logs = []
        os.makedirs("reports/screenshots", exist_ok=True)

    def log(self, step, field, action, status, page):
        timestamp = time.strftime("%H-%M-%S")
        screenshot = f"reports/screenshots/{timestamp}_{field.replace(' ', '_').replace('/', '_').replace('-', '_')}.png"
        page.screenshot(path=screenshot)

        self.logs.append({
            "time": timestamp,
            "step": step,
            "field": field,
            "action": action,
            "status": status,
            "screenshot": screenshot,
            "url": page.url
        })

    def save(self):
        with open("reports/report.json", "w") as f:
            json.dump(self.logs, f, indent=4)

    def confirmation_popup_visible(self, page):
        return page.locator("#confirmationPopup.active").count() > 0