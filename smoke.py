"""Optional browser test. Build first and install Playwright with Chromium."""
from io import BytesIO
from openpyxl import Workbook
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
        assert "1 repeated copy" in page.inner_text("#findings")
        assert "1 numeric value falls" in page.inner_text("#findings")
        with page.expect_file_chooser() as chooser:
            page.focus("#open")
            page.keyboard.press("Enter")
        chooser.value.set_files([])
        for route in ("privacy", "terms", "cookies", "refunds"):
            page.click(f'nav a[href="#/{route}"]')
            page.wait_for_selector("#policy h1:focus")
            assert page.is_hidden("#workspace")
            page.click('#policy a[href="#/"]')
            page.wait_for_selector("#workspace")
        assert not page.context.cookies()
        assert page.evaluate("!localStorage.length && !sessionStorage.length")
        page.fill("#match", "Dhaka")
        page.press("#match", "Enter")
        assert page.inner_text("#metrics strong") == "3"
        page.click("#clear")
        with page.expect_download() as filtered:
            page.evaluate("""() => {
                const search=document.querySelector('#search')
                search.value='Sylhet'
                search.dispatchEvent(new Event('input'))
                document.querySelector('#export').click()
            }""")
        csv = filtered.value.path().read_text()
        assert 'Dhaka' not in csv and csv.count('Sylhet') == 2
        page.click("#clear")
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
        book = Workbook()
        for name in ["Sales", "Revenue"]:
            sheet = book.create_sheet(name)
            sheet.append(["City", "X", "Y"])
            for i in range(1, 6):
                sheet.append(["Dhaka", i, i*2])
        buffer = BytesIO()
        book.save(buffer)
        page.set_input_files("#file", {"name":"sample.xlsx", "mimeType":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "buffer":buffer.getvalue()})
        page.wait_for_selector("#sheet")
        page.select_option("#sheet", label="Revenue")
        page.wait_for_selector("#title:has-text('Revenue')")
        page.select_option("#field", label="X")
        assert "Histogram" in page.inner_text("#bars")
        assert page.locator("#heat td").count() == 4
        assert page.pdf(prefer_css_page_size=True).startswith(b"%PDF")
        assert not errors and not requests, (errors, requests)
        print(width, "passed")
    browser.close()
server.shutdown()
