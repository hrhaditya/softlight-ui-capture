from playwright.sync_api import sync_playwright
import json
import time

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()

    page = context.new_page()
    page.goto("https://app.asana.com")

    print("\n👉 LOGIN MANUALLY in the browser window.")
    print("👉 After login fully completes and you see your workspace, come back here.")
    input("\nPress ENTER here once fully logged in...")

    # Save cookies
    cookies = context.cookies()
    with open("asana_cookies.json", "w") as f:
        json.dump(cookies, f, indent=2)

    print("\n✅ Cookies saved to asana_cookies.json")
    browser.close()

