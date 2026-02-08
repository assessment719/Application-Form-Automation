import re

def normalize(text: str) -> str:
    """Normalize text for comparison - remove punctuation and spaces"""
    text = re.sub(r'[^\w\s]', '', text.lower())
    return "".join(text.split())


def find_by_label_for(page, label_text):
    """
    Universal way: find element using <label for="id">
    Now searches only in visible application form after login
    """
    # First, check if we're in application form context
    app_container = page.locator("#applicationContainer.active")
    if app_container.is_visible():
        # Search within active application form only
        labels = app_container.locator("label")
    else:
        # Fallback to entire page (for login form)
        labels = page.locator("label")
    
    target = normalize(label_text)

    for i in range(labels.count()):
        lbl = labels.nth(i)
        text = normalize(lbl.inner_text())

        if target in text:
            for_attr = lbl.get_attribute("for")
            if for_attr:
                # Try to find within application form first
                if app_container.is_visible():
                    el = app_container.locator(f"#{for_attr}")
                    if el.count() > 0:
                        return el
                # Fallback to page-wide search
                return page.locator(f"#{for_attr}")

    return None


def get_step_of_element(element):
    step = element.get_attribute("data-step")
    return int(step) if step else 1