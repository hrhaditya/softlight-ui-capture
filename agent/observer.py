from bs4 import BeautifulSoup

def summarize_dom(html: str):
    soup = BeautifulSoup(html, "html.parser")

    clickables = []
    inputs = []

    # Buttons, links, divs acting as buttons
    for tag in soup.find_all(["button", "a", "div", "span"]):
        text = (tag.get_text() or "").strip()
        if text:
            selector = f"text={text[:80]}"
            clickables.append({
                "tag": tag.name,
                "selector": selector,
                "text": text
            })

    # Input-like fields
    for inp in soup.find_all(["input", "textarea"]):
        placeholder = (inp.get("placeholder") or "").strip()
        selector = f"input[placeholder='{placeholder}']" if placeholder else "input"
        inputs.append({
            "tag": inp.name,
            "selector": selector,
            "placeholder": placeholder
        })

    # Asana special editable divs
    for div in soup.find_all("div"):
        if div.get("contenteditable") == "true":
            fake_placeholder = div.get("data-placeholder", "").strip()
            text = div.get_text().strip()
            inputs.append({
                "tag": "div",
                "selector": "div[contenteditable='true']",
                "placeholder": fake_placeholder,
                "text": text
            })

    return {
        "clickables": clickables[:50],
        "inputs": inputs[:20]
    }
