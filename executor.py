from mapper import find_by_label_for, get_step_of_element


# ---------- HELPER FUNCTIONS ----------
def normalize(text: str) -> str:
    """Helper function to normalize text for comparison"""
    # Remove common punctuation and extra spaces
    import re
    text = re.sub(r'[^\w\s]', '', text.lower())
    return "".join(text.split())


# ---------- STEP NAVIGATION ----------

def go_to_step(page, step_no):
    while True:
        active = page.locator(".form-step.active")
        current_id = active.get_attribute("id")
        current = int(current_id.replace("formStep", ""))

        if current == step_no:
            break

        if current < step_no:
            page.locator("#nextBtn").click()
        else:
            page.locator("#prevBtn").click()

        page.wait_for_timeout(500)


# ---------- LOGIN ----------

def login(page, email, password):
    page.locator("#loginEmail").fill(email)
    page.locator("#loginPassword").fill(password)
    page.get_by_role("button", name="Login to Portal").click()
    page.wait_for_selector("#applicationContainer.active", timeout=10000)


# ---------- MATH SOLVER ----------

def solve_math(page):
    n1 = int(page.locator("#mathNum1").inner_text())
    n2 = int(page.locator("#mathNum2").inner_text())
    page.locator("#mathAnswer").fill(str(n1 + n2))
    page.locator("#mathAnswer").dispatch_event("change")


# ---------- UNIVERSAL RADIO ----------

def handle_radio(page, section_label, value):
    # Search within application form context
    app_container = page.locator("#applicationContainer.active")
    
    if app_container.is_visible():
        # 1. label for=id within application form
        labels = app_container.locator("label", has_text=value)
        for i in range(labels.count()):
            lbl = labels.nth(i)
            for_attr = lbl.get_attribute("for")
            if for_attr:
                r = app_container.locator(f"#{for_attr}")
                if r.count() > 0:
                    r.check()
                    if r.is_checked():
                        return True
                else:
                    r = page.locator(f"#{for_attr}")
                    if r.count() > 0:
                        r.check()
                        if r.is_checked():
                            return True

        # 2. section-based (Gender, Study Mode, etc.)
        section = app_container.locator("label", has_text=section_label)
        if section.count() > 0:
            radios = section.locator("xpath=ancestor::*//input[@type='radio']")
            for i in range(radios.count()):
                r = radios.nth(i)
                val = r.get_attribute("value")
                if val and val.lower() == value.lower():
                    r.check()
                    if r.is_checked():
                        return True

    # 3. fallback (page-wide search as last resort)
    radios = page.locator("input[type='radio']")
    for i in range(radios.count()):
        r = radios.nth(i)
        val = r.get_attribute("value")
        if val and val.lower() == value.lower():
            r.check()
            if r.is_checked():
                return True
        
        parent_text = r.locator("xpath=ancestor::*[1]").inner_text().lower()
        if value.lower() in parent_text:
            r.check()
            if r.is_checked():
                return True

    return False


# ---------- UNIVERSAL CHECKBOX ----------

def handle_checkbox(page, label):
    app_container = page.locator("#applicationContainer.active")
    
    # Try to match label text more flexibly
    search_label = normalize(label)
    
    if app_container.is_visible():
        labels = app_container.locator("label")
    else:
        labels = page.locator("label")
        
    for i in range(labels.count()):
        lbl = labels.nth(i)
        lbl_text = normalize(lbl.inner_text())
        
        # Check if our label is in the element's label text
        if search_label in lbl_text:
            for_attr = lbl.get_attribute("for")
            if for_attr:
                # Try application form first
                if app_container.is_visible():
                    cb = app_container.locator(f"#{for_attr}")
                    if cb.count() > 0:
                        cb.check()
                        if cb.is_checked():
                            return True
                # Fallback
                cb = page.locator(f"#{for_attr}")
                if cb.count() > 0:
                    cb.check()
                    if cb.is_checked():
                        return True
    return False


# ---------- FIND ELEMENT WITH FLEXIBLE MATCHING ----------

def find_element_by_label_flexible(page, label_text):
    """Find element by label text with flexible matching"""
    # Try exact match first
    element = find_by_label_for(page, label_text)
    if element and element.count() > 0:
        return element
    
    # Try without punctuation
    import re
    clean_label = re.sub(r'[^\w\s]', '', label_text)
    if clean_label != label_text:
        element = find_by_label_for(page, clean_label)
        if element and element.count() > 0:
            return element
    
    # Try partial match
    app_container = page.locator("#applicationContainer.active")
    if app_container.is_visible():
        labels = app_container.locator("label")
    else:
        labels = page.locator("label")
    
    target = normalize(label_text)
    
    for i in range(labels.count()):
        lbl = labels.nth(i)
        text = normalize(lbl.inner_text())
        
        # Check if target is in text OR text is in target
        if target in text or text in target:
            for_attr = lbl.get_attribute("for")
            if for_attr:
                if app_container.is_visible():
                    el = app_container.locator(f"#{for_attr}")
                    if el.count() > 0:
                        return el
                return page.locator(f"#{for_attr}")
    
    return None


# ---------- MAIN EXECUTION ----------

def execute_action(page, step, action, reporter):
    label = action.get("fieldLabel")
    act = action.get("action")

    try:
        success = False

        # RADIO
        if act == "radio":
            success = handle_radio(page, label, action["value"])

        # CHECKBOX
        elif act == "checkbox":
            success = handle_checkbox(page, label)

        # MATH
        elif act == "mathSolve":
            solve_math(page)
            success = True

        else:
            # 🔎 Find element with flexible matching
            temp_el = find_element_by_label_flexible(page, label)
            if not temp_el or temp_el.count() == 0:
                # If not found, try direct search by partial text
                labels = page.locator("label")
                target = normalize(label)
                for i in range(labels.count()):
                    lbl = labels.nth(i)
                    text = normalize(lbl.inner_text())
                    if target in text:
                        for_attr = lbl.get_attribute("for")
                        if for_attr:
                            temp_el = page.locator(f"#{for_attr}")
                            break
                
                if not temp_el or temp_el.count() == 0:
                    # Last resort: try to find by placeholder or other attributes
                    inputs = page.locator("input, textarea, select")
                    for i in range(inputs.count()):
                        inp = inputs.nth(i)
                        placeholder = inp.get_attribute("placeholder")
                        if placeholder and label.lower() in placeholder.lower():
                            temp_el = inp
                            break
                
                if not temp_el or temp_el.count() == 0:
                    raise Exception(f"Element '{label}' not found")

            # Get step from data-step attribute or parent form-step
            step_no = get_step_of_element(temp_el)
            if not step_no:
                # Try to find the parent form-step
                parent_step = temp_el.locator("xpath=ancestor::div[contains(@class, 'form-step')]")
                if parent_step.count() > 0:
                    step_id = parent_step.get_attribute("id")
                    if step_id:
                        step_no = int(step_id.replace("formStep", ""))

            if not step_no:
                step_no = 1  # Default to first step

            # 🚶 Navigate to correct step
            go_to_step(page, step_no)

            # 🔎 Re-find after step change
            el = find_element_by_label_flexible(page, label)
            if not el or el.count() == 0:
                # Final fallback: search in current active step
                active_step = page.locator(".form-step.active")
                labels = active_step.locator("label")
                target = normalize(label)
                for i in range(labels.count()):
                    lbl = labels.nth(i)
                    text = normalize(lbl.inner_text())
                    if target in text:
                        for_attr = lbl.get_attribute("for")
                        if for_attr:
                            el = active_step.locator(f"#{for_attr}")
                            break
                
                if not el or el.count() == 0:
                    raise Exception(f"Element '{label}' not found after step navigation")

            # ✍️ Perform action + trigger JS validation
            if act in ["input", "textarea"]:
                el.fill(action["value"])
                el.dispatch_event("change")
                # Verify the value was set
                current_value = el.input_value()
                success = current_value == action["value"]

            elif act == "dropdown":
                # Try to select by visible text first
                try:
                    el.select_option(label=action["value"])
                except:
                    # If that fails, try by value
                    el.select_option(value=action["value"])
                el.dispatch_event("change")
                success = True

            elif act == "fileUpload":
                el.set_input_files(action["filePath"])
                el.dispatch_event("change")
                success = True

        if not success:
            raise Exception("Verification failed")

        reporter.log(step, label, act, "Success", page)

    except Exception as e:
        reporter.log(step, label, act, f"Failed: {e}", page)
        # Don't re-raise, continue with next action