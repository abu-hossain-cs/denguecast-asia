# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright"]
# ///
"""Local browser QA with fixture positions. Only two fixed weather points can go online."""

import json
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

BASE = Path("site/live")
POINTS = {}
for code in ["MYS", "BGD"]:
    for f in json.loads((BASE / (code + ".geojson")).read_text())["features"]:
        p = f["properties"]
        if p["id"] in {"MY-14", "BD-C"}:
            POINTS[tuple(p["point"])] = p["id"]


def run():
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(BASE))
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    output = Path(os.environ["QA_OUT"])
    output.mkdir(exist_ok=True, parents=True)
    captures = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROME_BIN"), headless=True
        )
        for width in (1440, 390, 320):
            page = browser.new_page(
                viewport=dict(width=width, height=950 if width > 420 else 844)
            )
            errors = []
            requests = []
            page.on("pageerror", lambda e, log=errors: log.append(str(e)))
            page.set_default_timeout(45000)
            page.add_init_script("""window.attempts=0;
            Object.defineProperty(navigator, 'geolocation',{value:{getCurrentPosition(ok,no){
                attempts++;
                if(attempts==1)return no({code:1});
                const p=attempts===2?[0,0]:[3.13912345,101.6869764];
                ok({coords:{latitude:p[0], longitude:p[1]}});
                }}});""")

            def serve(route, request, seen=requests):
                url = route.request.url
                q = parse_qs(urlsplit(url).query)
                point = tuple(float(q[k][0]) for k in ("longitude", "latitude"))
                assert point in POINTS and "13912345" not in url and "6869764" not in url
                seen.append(POINTS[point])
                if url not in captures:
                    captures[url] = urlopen(url, timeout=30).read()
                route.fulfill(body=captures[url], content_type="application/json")

            page.route("https://api.open-meteo.com/**", serve)
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.wait_for_selector("#areas button")
            page.evaluate("document.fonts.ready")
            assert not requests and page.evaluate("attempts") == 0
            assert page.locator("#areas button").count() == 16
            if width in (1440, 390):
                page.screenshot(
                    path=str(output / ("desktop.png" if width == 1440 else "mobile.png"))
                )
            page.click("#locate")
            assert "denied" in page.inner_text("#locstatus")
            page.click("#locate")
            assert "outside" in page.inner_text("#locstatus") and not requests
            page.click("#locate")
            page.wait_for_selector(".comparison")
            assert requests == ["MY-14"] and page.locator(".day").count() == 8
            page.click("#back")
            page.fill("#search", "Kuala")
            page.press("#search", "Enter")
            assert "Cached" in page.inner_text("#weather") and len(requests) == 1
            page.click("[data-country=BD]")
            assert page.locator("#areas button").count() == 8
            page.fill("#search", "Dhaka")
            page.press("#search", "Enter")
            page.wait_for_selector(".comparison")
            assert requests == ["MY-14", "BD-C"]
            if width == 390:
                page.locator(".detail").screenshot(path=str(output / "weather.png"))
            for lang in ["bn", "ms", "en"]:
                page.select_option("#language", lang)
                assert page.locator(".comparison").count() == 1
                assert (
                    "No verified dengue forecast yet - awaiting official data"
                    in page.inner_text("#safety")
                )
                assert page.evaluate("document.documentElement.scrollWidth") <= width
                assert page.locator("#translation").is_visible() == (lang != "en")
            assert page.evaluate("!localStorage.length && !sessionStorage.length")
            page.context.set_offline(True)
            page.click("#weather button")
            assert "Offline" in page.inner_text("#weather")
            page.context.set_offline(False)
            assert not errors, errors
            page.close()
            print("Browser OK", width, flush=True)
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    run()
