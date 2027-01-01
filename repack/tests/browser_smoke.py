"""Optional Playwright smoke test of the two-column composer and clipboard."""
import sys
import os
import tempfile
import threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright
from repack.server import make_server

with tempfile.TemporaryDirectory() as tmp:
    server = make_server(tmp, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, executable_path=os.environ.get("CHROMIUM_EXECUTABLE"), args=["--no-sandbox"])
            context = browser.new_context(permissions=["clipboard-read", "clipboard-write"], viewport={"width": 1280, "height": 900})
            page = context.new_page()
            page.goto(f"http://127.0.0.1:{server.server_port}")
            page.once("dialog", lambda dialog: dialog.accept("Test topic"))
            page.get_by_role("button", name="New topic", exact=True).click()
            page.get_by_label("Seed material", exact=True).fill("Original material")
            page.get_by_label("Add scope", exact=True).select_option("Design")
            page.get_by_label("Add scope", exact=True).select_option("Critique")
            page.get_by_role("button", name="Move scope up").last.click()
            page.get_by_label("Add question", exact=True).select_option("What is the smallest viable solution?")
            page.get_by_label("Your answer (optional)", exact=True).fill("Two main entities")
            page.get_by_label("Add deliverable", exact=True).select_option("Specification")
            page.get_by_role("button", name="Copy instruction").click()
            page.get_by_text("Session instruction copied", exact=True).wait_for()
            clip = page.evaluate("navigator.clipboard.readText()")
            assert clip.index("1. **Critique**") < clip.index("2. **Design**"), clip
            assert "Two main entities" in clip
            assert page.locator(".layout > *").count() == 2
            assert page.locator("#preview").count() == 0
            page.get_by_role("button", name="Save", exact=False).first.click()
            page.get_by_text("Workspace saved", exact=True).wait_for()
            page.reload()
            page.get_by_label("Seed material", exact=True).wait_for()
            assert page.get_by_label("Seed material", exact=True).input_value() == "Original material"
            browser.close()
            print("Browser smoke passed")
    finally:
        server.shutdown(); server.server_close(); thread.join()
