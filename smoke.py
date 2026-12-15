"""Optional browser test. Build first and install Playwright with Chromium."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os
from playwright.sync_api import sync_playwright

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="dist"))
Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROME_PATH"))
    for width in [1280, 375]:
        page = browser.new_page(viewport={"width": width, "height": 900})
        errors, requests = [], []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(f"http://127.0.0.1:{server.server_port}")
        page.set_default_timeout(3000)
        page.wait_for_selector("#plot")
        assert page.eval_on_selector("body", "e=>e.scrollWidth<=innerWidth")
        page.on("request", lambda req: requests.append(req.url))
        page.check("#unique")
        page.wait_for_selector("#metrics strong:text-is('9')")
        page.click("#theme")
        page.fill("#search","Sylhet")
        page.wait_for_selector("#metrics strong:text-is('2')")
        assert page.is_hidden("#plot")
        def upload(data):
            page.set_input_files("#file", {"name":"local.csv","mimeType":"text/csv","buffer":data})
        upload(b'x,y\n1,2\n2,4\n3,6')
        page.wait_for_selector("#plot")
        assert "R² = 1" in page.inner_text("#model")
        with page.expect_download() as result:
            page.click("#export")
        assert "3,6" in result.value.path().read_text()
        upload(b'x,x\n1,2')
        page.wait_for_selector("#error:not(:empty)")
        assert not errors and not requests, (errors, requests)
        print(width, "passed")
    browser.close()
server.shutdown()
