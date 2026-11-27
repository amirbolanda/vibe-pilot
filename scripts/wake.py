"""Open the Streamlit app in a real (headless) browser so it counts as a visit.
If the app is asleep, click the "Yes, get this app back up!" button."""
import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

URL = os.environ.get("APP_URL", "https://vibeperfume.streamlit.app")
WAKE_BUTTON = re.compile(r"get this app back up", re.I)


def click_wake_button(page):
    # The button may sit in the main page or inside an iframe, so check all frames.
    for frame in page.frames:
        button = frame.get_by_role("button", name=WAKE_BUTTON)
        if button.count() > 0:
            button.first.click()
            return True
    return False


def app_is_loaded(page):
    for frame in page.frames:
        if frame.locator('[data-testid="stApp"]').count() > 0:
            return True
    return False


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_timeout(8_000)

        if click_wake_button(page):
            print("App was asleep: clicked the wake-up button.")
        else:
            print("No wake-up button found (app was probably already awake).")

        # Wait up to 3 minutes for the app to finish loading.
        deadline = time.time() + 180
        while time.time() < deadline:
            if app_is_loaded(page):
                break
            page.wait_for_timeout(3_000)
        else:
            print("ERROR: app did not load within 3 minutes.")
            browser.close()
            sys.exit(1)

        # Stay on the page a bit so the visit is registered as real traffic.
        page.wait_for_timeout(20_000)
        print("OK: app is awake and loaded.")
        browser.close()


if __name__ == "__main__":
    main()
