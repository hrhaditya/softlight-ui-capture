import time
from typing import Optional, Tuple
from playwright.sync_api import sync_playwright

class BrowserController:
    def __init__(
        self,
        headless: bool = False,
        user_data_dir: Optional[str] = None,
        viewport: Tuple[int, int] = (1400, 900),
        slow_mo: Optional[int] = None,
    ):
        self.p = sync_playwright().start()
        self._persistent_context = user_data_dir is not None

        if self._persistent_context:
            self.context = self.p.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                headless=headless,
                viewport={"width": viewport[0], "height": viewport[1]},
                slow_mo=slow_mo,
            )
            self.browser = None
            self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        else:
            self.browser = self.p.chromium.launch(headless=headless, slow_mo=slow_mo)
            self.context = self.browser.new_context(
                viewport={"width": viewport[0], "height": viewport[1]}
            )
            self.page = self.context.new_page()

    def goto(self, url: str, wait_until: str = "domcontentloaded"):
        try:
            self.page.goto(url, wait_until=wait_until, timeout=60000)
        except Exception as e:
            print("[Controller] GOTO failed:", e)

    # >>> REPLACED: robust click with force fallback
    def click(self, selector: str):
        try:
            # Try normal click first
            self.page.locator(selector).first.click(timeout=8000)
            time.sleep(0.4)
        except Exception as e:
            print(f"[Controller] Click failed for '{selector}': {e}")
            # Force click if blocked by overlay/intercept
            try:
                self.page.locator(selector).first.click(force=True, timeout=8000)
                print(f"[Controller] Force click succeeded for '{selector}'")
                time.sleep(0.4)
            except Exception as e2:
                print(f"[Controller] Force click also failed: {e2}")

    def type(self, selector: str, text: str):
        el = self.page.locator(selector).first
        try:
            el.fill(text, timeout=8000)
            return
        except:
            pass
        try:
            el.click(timeout=8000)
            self.page.keyboard.type(text)
            return
        except:
            pass
        print(f"[Controller] Type failed for '{selector}'")

    def press_key(self, key: str):
        try:
            self.page.keyboard.press(key)
        except Exception as e:
            print("[Controller] Key press failed:", e)

    def close(self):
        try:
            self.context.close()
            if self.browser:
                self.browser.close()
            self.p.stop()
        except:
            pass

    def current_url(self) -> str:
        try:
            return self.page.url
        except:
            return ""

    def current_title(self) -> str:
        try:
            return self.page.title()
        except:
            return ""

    def capture_screenshot(self, path: str, full_page: bool = False):
        self.page.screenshot(path=path, full_page=full_page)

    # >>> UPGRADED: prioritizes aria-label, supports role=button/a, and inputs/contenteditable
    def extract_ui_summary(self):
        """
        Enhanced extraction for modern UIs (Asana/Notion):
        - Prioritize aria-label (stable)
        - Fall back to inner text
        - Include anchors and generic buttons
        - Include inputs and contenteditable fields
        """
        summary = {"clickables": [], "inputs": []}
        page = self.page

        # Buttons / clickable things
        for el in page.query_selector_all("[role='button'], button, a, [aria-label]"):
            try:
                aria = el.get_attribute("aria-label") or ""
                text = (el.inner_text() or "").strip()
                label = aria if aria else text
                if not label:
                    continue
                if aria:
                    sel = f'[aria-label="{label}"]'
                elif el.evaluate("e => e.tagName.toLowerCase()") == "a":
                    sel = f'text="{label}"'
                else:
                    # Role name approach helps with Playwright’s role selectors
                    sel = f'text="{label}"'
                summary["clickables"].append({
                    "text": label[:80],
                    "selector": sel,
                    "tag": el.evaluate("e => e.tagName.toLowerCase()")
                })
            except:
                pass

        # Inputs / textareas / contenteditable
        for i in page.query_selector_all("input, textarea, [contenteditable='true']"):
            try:
                placeholder = (i.get_attribute("placeholder") or "").strip()
                tag = i.evaluate("e => e.tagName.toLowerCase()")
                sel = f'{tag}[placeholder="{placeholder}"]' if placeholder else tag
                if i.get_attribute("contenteditable") == "true":
                    sel = "[contenteditable='true']"
                summary["inputs"].append({
                    "placeholder": placeholder,
                    "selector": sel,
                    "tag": tag,
                })
            except:
                pass

        summary["clickables"] = summary["clickables"][:60]
        summary["inputs"] = summary["inputs"][:20]
        return summary
