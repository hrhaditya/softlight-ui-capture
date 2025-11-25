from playwright.sync_api import sync_playwright
import os

with sync_playwright() as p:
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    user_data_dir = os.path.abspath("chrome_user_data_asana")

    browser = p.chromium.launch_persistent_context(
        user_data_dir=user_data_dir,
        executable_path=chrome_path,
        headless=False,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars"
        ]
    )

    page = browser.new_page()
    page.goto("https://asana.com/login")

    print("\n👉 Login in the Chrome window.")
    print("👉 When you're inside Asana, come back here and press ENTER.\n")
    input("Press ENTER when logged in: ")

    print("✅ Login saved! Close the Chrome window now.")
