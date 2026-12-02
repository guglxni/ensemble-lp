from pathlib import Path
import hashlib
import json
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
URL = "http://127.0.0.1:5173/"
results = {}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    desktop = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
    desktop.emulate_media(reduced_motion="reduce")
    desktop.goto(URL, wait_until="networkidle")
    desktop.wait_for_selector("h1")
    desktop.wait_for_function("document.querySelectorAll('input').length >= 10")
    desktop.screenshot(path=OUT / "forecast-studio-desktop.png", full_page=True)
    results["desktop"] = {
        "title": desktop.title(),
        "inputs": desktop.locator("input").count(),
        "buttons": desktop.locator("button").all_text_contents(),
        "documentWidth": desktop.evaluate("document.documentElement.scrollWidth"),
        "viewportWidth": desktop.evaluate("window.innerWidth"),
    }
    desktop.get_by_role("button", name="Apply deliberate Alice example").click()
    desktop.get_by_role("button", name="Compute synthetic target").click()
    desktop.wait_for_function("!document.querySelector('button[type=submit]').disabled")
    desktop.wait_for_timeout(1000)
    desktop.screenshot(path=OUT / "forecast-studio-desktop-updated.png", full_page=True)
    results["desktopUpdated"] = {
        "status": desktop.locator(".result-status").inner_text(),
        "staleNoticeCount": desktop.get_by_text("STALE — preview not rerun", exact=False).count(),
    }

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    mobile.emulate_media(reduced_motion="reduce")
    mobile.goto(URL, wait_until="networkidle")
    mobile.wait_for_selector("h1")
    mobile.wait_for_function("document.querySelectorAll('input').length >= 10")
    mobile.screenshot(path=OUT / "forecast-studio-mobile.png", full_page=True)
    results["mobile"] = {
        "inputs": mobile.locator("input").count(),
        "documentWidth": mobile.evaluate("document.documentElement.scrollWidth"),
        "viewportWidth": mobile.evaluate("window.innerWidth"),
        "horizontalOverflow": mobile.evaluate("document.documentElement.scrollWidth > window.innerWidth"),
        "minimumInputHeight": mobile.evaluate("Math.min(...Array.from(document.querySelectorAll('input')).map(x => x.getBoundingClientRect().height))"),
    }
    browser.close()

for name in ["forecast-studio-desktop.png", "forecast-studio-desktop-updated.png", "forecast-studio-mobile.png"]:
    path = OUT / name
    results.setdefault("screenshots", {})[name] = {
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
(OUT / "capture-results.json").write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps(results, indent=2))
