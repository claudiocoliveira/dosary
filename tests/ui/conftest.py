import functools
from datetime import datetime, timezone
import http.server
import os
import threading

import pytest

playwright = pytest.importorskip("playwright.sync_api")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SHADOW = "dosary-panel >> "
NOW = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


@pytest.fixture(scope="session")
def server():
    handler = functools.partial(_QuietHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/tests/ui/harness.html"
    httpd.shutdown()


@pytest.fixture(scope="session")
def browser():
    with playwright.sync_playwright() as p:
        b = p.chromium.launch(env={**os.environ, "LANG": "en_GB.UTF-8", "LC_ALL": "en_GB.UTF-8"})
        yield b
        b.close()


class Panel:
    def __init__(self, page):
        self.page = page
        self.errors = []
        page.on("pageerror", lambda e: self.errors.append(str(e)))

    def q(self, selector):
        return self.page.locator(SHADOW + selector)

    def click(self, selector):
        self.q(selector).first.click()
        self.page.wait_for_timeout(150)

    def visible(self, selector):
        loc = self.q(selector)
        return loc.count() > 0 and loc.first.is_visible()

    def count(self, selector):
        return self.q(selector).count()

    def js(self, code):
        return self.page.evaluate(code)

    def el(self, expression):
        return self.js(f"() => {{ const el = document.querySelector('dosary-panel'); return {expression}; }}")

    def writes(self):
        return [c for c in self.js("window.__calls") if c[0] != "GET"]

    def last(self):
        w = self.writes()
        return w[-1] if w else None

    def rows(self):
        return self.count("#history .h-row")

    def open_entry(self, index=0):
        self.q("#history .h-row").nth(index).click()
        self.page.wait_for_timeout(100)

    def editable_entries(self):
        found = 0
        for i in range(self.rows()):
            self.open_entry(i)
            if self.count("#histDetail button[data-edit]"):
                found += 1
            if self.visible("#histDetail .pane-close"):
                self.click("#histDetail .pane-close")
        return found

    def toast(self):
        return self.q("#toast").text_content() or ""

    def accept_warning(self):
        self.page.wait_for_timeout(200)
        if self.visible("#dialogOk"):
            self.click("#dialogOk")
            self.page.wait_for_timeout(250)

    def sheet_open(self):
        return self.el("!el.shadowRoot.getElementById('sheet').hidden")

    def tab(self, name):
        self.click(f'nav button[data-tab="{name}"]')

    def settings(self, sub):
        self.tab("settings")
        if self.visible("#setBack"):
            self.click("#setBackBtn")
        if self.visible("#setMenu"):
            self.click(f'#setMenu button[data-sub="{sub}"]')
        else:
            self.click(f'#setSeg button[data-sub="{sub}"]')


@pytest.fixture
def open_panel(server, browser):
    contexts = []

    def _open(layout="classic", width=1280, height=900, lang="en", perms="admin", extra=""):
        ctx = browser.new_context(viewport={"width": width, "height": height}, locale="en-GB", timezone_id="UTC", has_touch=width < 900)
        ctx.clock.set_fixed_time(NOW)
        ctx.add_init_script(f"localStorage.setItem('dosary.layout', '{layout}')")
        contexts.append(ctx)
        page = ctx.new_page()
        panel = Panel(page)
        page.goto(f"{server}?lang={lang}&perms={perms}{extra}")
        page.wait_for_function("() => { const el = document.querySelector('dosary-panel'); return el && el._built; }")
        page.wait_for_timeout(200)
        return panel

    yield _open
    for ctx in contexts:
        ctx.close()
