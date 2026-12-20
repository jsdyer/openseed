"""Exercise the built starter at a project subpath in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import shutil
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    screenshots = ROOT / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        shutil.copytree(ROOT / "dist", Path(temporary) / "example-tool")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=temporary))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
                page = browser.new_page(viewport={"width": 1280, "height": 1000})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.wait_for_selector(".card")
                page.locator('#canada a').first.click()
                page.get_by_role('heading',name='Anne of Green Gables (Version 7)').wait_for()
                assert page.locator('.card').count()==1
                page.locator('#canada a[href="./canadian-torrents/"]').click()
                assert page.locator('.card').count()==6
                page.locator('a[href*="#kind="]').click()
                page.wait_for_function("document.querySelector('#kind').value==='Canadian culture'")
                assert page.locator('.card').count()==6
                page.goto(f"http://127.0.0.1:{server.server_port}/example-tool/")
                page.wait_for_function("document.querySelector('#kind').value==='' && document.querySelector('.card')")
                initial = page.locator(".card").count()
                assert initial > 5
                page.select_option("#method","file")
                assert page.locator('.method[data-type="file"]').count()>0
                assert page.locator('.method[data-type="torrent"]').count()==0
                page.select_option("#method","torrent")
                assert page.locator('.method[data-type="torrent"]').count()>0
                assert page.locator('.method[data-type="file"]').count()==0
                page.locator('#reset').click()
                assert page.locator('#method').input_value()==""
                page.locator("#kind").select_option("Linux")
                assert page.locator(".card").count() > 0
                page.locator("#speed").select_option("3000")
                comparison = page.locator('.card a[href*="/distropilot/records/install-images/"]').first
                assert "speed=3000" in comparison.get_attribute("href")
                page.locator("#query").fill("Debian amd64")
                assert page.locator(".card").count() > 0
                assert "amd64" in page.locator(".card").first.inner_text()
                page.locator("#query").fill('<img src=x onerror="alert(1)">')
                assert page.locator(".card").count() == 0
                assert page.locator("img").count() == 0
                page.locator("#reset").click()
                assert page.locator(".card").count() == initial
                page.locator("#kind").select_option("Research data")
                assert "selected file" in page.locator(".card").first.inner_text()
                page.locator("#reset").click()
                page.screenshot(path=str(screenshots / "desktop.png"), full_page=True)
                page.set_viewport_size({"width": 390, "height": 844})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=str(screenshots / "mobile.png"), full_page=True)
                page.set_viewport_size({"width":320,"height":800})
                page.locator("#more").click()
                assert page.locator(".card").count()>initial
                page.locator('[data-kind="Canadian data"]').click()
                assert page.locator('a[href*="priceatlas"]').count()==1
                page.locator('#speed').select_option('0.056')
                page.locator('#order').select_option('small')
                assert page.locator('.duration').count()>0
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.get_by_text("How long would a film take on dial-up?").click()
                page.locator(".card h2",has_text="Elephants Dream").wait_for()
                assert page.locator("#speed").input_value()=="0.056"
                assert page.locator(".card").count()==1
                page.locator('.notes a[href="./canadian-data/"]').click()
                page.locator('a[href*="ca%3A18100245"]').click()
                page.locator('a[href*="priceatlas"]').wait_for()
                assert page.locator('.card').count()==1
                page.locator('#reset').click()
                assert page.locator('.card').count()==initial
                assert not errors, errors
                browser.close()
            print("Browser checks passed: real catalogue, combined filters, safe text, reset and mobile layout")
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
