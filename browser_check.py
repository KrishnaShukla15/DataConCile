"""Exercise the demo on GitHub's Linux runner using its preinstalled Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

Path("previews").mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    for width in (1440, 390):
        page = browser.new_page(viewport={"width": width, "height": 960})
        page.set_default_timeout(30000)
        try:
            page.goto("http://127.0.0.1:8501")
            page.get_by_text("Dataset A match rate: 28.57%", exact=False).first.wait_for()
            page.get_by_role("button", name="Accept", exact=True).click()
            page.get_by_text("Dataset A match rate: 42.86%", exact=False).first.wait_for()
            with page.expect_download() as export:
                page.get_by_text("Download full Excel report").first.click()
            assert export.value.suggested_filename.endswith(".xlsx")
            assert page.get_by_test_id("stException").count() == 0
            print(f"Passed browser check at {width}px")
        finally:
            page.screenshot(path=f"previews/result-{width}.png", full_page=True)
            page.close()
    browser.close()
