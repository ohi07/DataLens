"""Run against a production build. Set AXE_PATH to a local axe.min.js."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from threading import Thread
from playwright.sync_api import sync_playwright

server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="dist"))
Thread(target=server.serve_forever, daemon=True).start()
issues = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROME_PATH"))
    for width in (1280, 320):
        page = browser.new_page(viewport={"width": width, "height": 850})
        page.goto(f"http://127.0.0.1:{server.server_port}/")
        page.add_script_tag(path=os.environ["AXE_PATH"])

        def scan(state):
            result = page.evaluate("""async () => ({
              overflow: document.body.scrollWidth > innerWidth,
              violations: (await axe.run()).violations.map(v=>[v.id,v.nodes[0].target])
            })""")
            if result["overflow"] or result["violations"]:
                issues.append((width, state, result))

        for theme in ("light", "dark"):
            if theme == "dark":
                page.click("#theme")
            for key in ("", "privacy", "terms", "refunds", "cookies"):
                page.evaluate('(key)=>location.hash="/"+key', key)
                page.wait_for_selector("#policy h1" if key else "#workspace")
                scan((theme, key or "dashboard"))
            page.evaluate('location.hash="/"')
            page.wait_for_selector("#workspace")
        page.click("summary")
        page.wait_for_selector("#pairs td")
        scan("expanded data")
        page.fill("#search", "no-such-record")
        page.wait_for_selector("#status:not(.sr-only)")
        scan("empty")
    browser.close()
server.shutdown()
assert not issues, issues
print("24 browser states passed axe and horizontal overflow checks")
