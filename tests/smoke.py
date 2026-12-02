"""Smoke + accessibility test for Philly Climate Story.

Serves the site locally, replaces every outside data source with small fake
fixtures (so the test never depends on City, Census or FEMA uptime), clicks
through the main flows, and fails on any JavaScript error.

Run:  python tests/smoke.py
Optional env:
  CHROME_PATH  path to a Chrome/Chromium binary (default: Playwright's own)
  AXE_PATH     path to axe.min.js; if set, runs an axe-core accessibility scan
               and fails on serious or critical issues
  SHOTS_DIR    folder to save screenshots in
"""
import functools, http.server, json, os, random, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8765
BASE = f"http://127.0.0.1:{PORT}/index.html"
failures = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


# ── Fake data: a 8x6 grid of square "tracts" over the city ──────────────────
random.seed(1)
feats = []
sub = [["S1810_C03_001E", "S1901_C01_012E", "state", "county", "tract"]]
prof = [["DP04_0058PE", "state", "county", "tract"]]
for i in range(8):
    for j in range(6):
        x0, y0 = -75.25 + i * 0.03, 39.92 + j * 0.03
        tr = f"{(i * 6 + j + 1) * 100:06d}"
        hvi = random.uniform(-6, 6)
        feats.append({"type": "Feature",
                      "geometry": {"type": "Polygon", "coordinates": [[[x0, y0], [x0 + .03, y0], [x0 + .03, y0 + .03], [x0, y0 + .03], [x0, y0]]]},
                      "properties": {"geoid10": "42101" + tr, "name10": str(i * 6 + j + 1), "hvi_score": hvi,
                                     "hei_score": hvi + random.uniform(-1, 1), "hsi_score": hvi + random.uniform(-2, 2), "year": 2023}})
        sub.append([str(round(10 + max(0, hvi) * 2 + random.uniform(0, 5), 1)),
                    str(int(90000 - hvi * 6000)) if j != 2 else "-666666666", "42", "101", tr])
        prof.append([str(round(20 + hvi * 3, 1)), "42", "101", tr])
COUNCIL = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"district": 3},
           "geometry": {"type": "Polygon", "coordinates": [[[-75.3, 39.9], [-74.9, 39.9], [-74.9, 40.2], [-75.3, 40.2], [-75.3, 39.9]]]}}]}
CORS = {"access-control-allow-origin": "*"}


# The site reads Census numbers from data/acs-*.json snapshots (made by scripts/fetch_census.py)
SNAP_OLD = {"retrieved": "test", "tracts": {
    row[2] + row[3] + row[4]: [float(row[0]), (int(row[1]) if int(row[1]) >= 0 else None), float(p_[0])]
    for row, p_ in zip(sub[1:], prof[1:])}}
SNAP_NEW = {"retrieved": "test", "tracts": {"42101020000": [31.4, 41000, 44.0]}}


def route(r):
    u = r.request.url
    if u.endswith("/data/acs-2015-2019.json"):
        return r.fulfill(json=SNAP_OLD)
    if u.endswith("/data/acs-2020-2024.json"):
        return r.fulfill(json=SNAP_NEW)
    if u.startswith(f"http://127.0.0.1:{PORT}/"):
        return r.continue_()
    if "heat_vulnerability_ct" in u:
        return r.fulfill(json={"type": "FeatureCollection", "features": feats}, headers=CORS)
    if "Council_Districts" in u:
        return r.fulfill(json=COUNCIL, headers=CORS)
    if "api.census.gov" in u:
        failures.append("page called the Census API directly (it needs a key; use the data/ snapshots)")
        return r.abort()
    if "tigerweb" in u:
        return r.fulfill(json={"features": [{"attributes": {"GEOID": "42101020000", "BASENAME": "200"}}]}, headers=CORS)
    if "NFHL" in u and "/query" in u:
        return r.fulfill(json={"features": [{"attributes": {"FLD_ZONE": "AE", "ZONE_SUBTY": None, "SFHA_TF": "T"}}]}, headers=CORS)
    if "nominatim" in u:
        return r.fulfill(json=[{"lat": "39.95", "lon": "-75.20", "display_name": "S 7th St, Queen Village, Philadelphia, PA"}], headers=CORS)
    return r.abort()  # fonts, map tiles, analytics: not needed offline


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    httpd = serve()
    shots = os.environ.get("SHOTS_DIR")
    launch = {"args": ["--no-sandbox"]}
    if os.environ.get("CHROME_PATH"):
        launch["executable_path"] = os.environ["CHROME_PATH"]
    with sync_playwright() as p:
        b = p.chromium.launch(**launch)
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("**/*", route)
        pg.goto(BASE)
        pg.wait_for_function("() => document.querySelector('#st-acs').dataset.state!=='loading'", timeout=15000)
        for k in ("hvi", "acs", "cd", "hood"):
            check(pg.get_attribute(f"#st-{k}", "data-state") == "ok", f"data source '{k}' loads")
        check("%" in pg.inner_text("#overlapHead"), "overlap headline is computed")
        check(pg.locator("#tourStage .tour-card").count() == 2, "guided tour shows a pair of blocks")
        pg.click("#tourNext"); check("Stop 2" in pg.inner_text("#tourCount"), "tour advances")
        check(pg.locator("svg[aria-labelledby]").count() >= 2, "tour rowhouses render")
        ids = pg.evaluate("[...document.querySelectorAll('[id]')].map(e=>e.id)")
        check(len(ids) == len(set(ids)), "no duplicate ids on the page")

        # Address search → your block
        pg.fill("#addr", "7th and South"); pg.click("#finder button[type=submit]")
        pg.wait_for_function("() => !document.querySelector('#blockFull').hidden", timeout=5000)
        pg.wait_for_function("() => document.querySelector('.fact.dis .s').textContent.includes('2020')", timeout=5000)
        title = pg.inner_text("#blockTitle")
        check("tract" in title and "District 3" in title, f"block title names place, tract and district ({title})")
        check("·" in title and not title.startswith("Tract"), "block title leads with a neighborhood name")
        check(pg.inner_text(".fact.flood .v") == "High", "FEMA flood zone shows at the searched point")
        check("2020–2024" in pg.inner_text(".fact.dis .s"), "newer Census figures show for the searched point")
        check(pg.inner_text(".fact.dis .v") == "31%", "newer Disabled share is used")
        letter = pg.input_value("#letterText")
        check("Jamie Gauthier" in letter and "2020–2024" in letter, "letter names the Councilmember and cites years")
        check("api.anthropic.com" not in pg.content(), "no client-side AI API call")
        check("api.census.gov" not in pg.content(), "no direct Census API call (needs a key)")

        # Map, layers, flood overlay, table
        n_paths = pg.locator("#map path.leaflet-interactive").count()
        check(pg.evaluate("!!window.L") and n_paths >= 48, f"map draws every tract ({n_paths} shapes)")
        pg.check("input[name=layer][value=nocar]"); check("car" in pg.inner_text("#legendTitle"), "map layer switches")
        fema = []
        pg.on("request", lambda r: "NFHL/MapServer/export" in r.url and fema.append(r.url))
        pg.check("#floodToggle"); pg.wait_for_timeout(300); check(bool(fema), "FEMA flood overlay requested")
        pg.click("#tableDetails summary")
        check(pg.locator("#tractTable tbody tr").count() == 48, "table lists every tract")
        pg.click("th button[data-sort=hood]")
        pg.locator("#tractTable tbody tr >> nth=0 >> button").click(); pg.wait_for_timeout(200)
        check(pg.inner_text(".fact.flood .v") == "Search an address", "picking from the table clears the point-only facts")

        # Accessibility scan (CI)
        axe = os.environ.get("AXE_PATH")
        if axe:
            pg.add_script_tag(path=axe)
            res = pg.evaluate("axe.run(document, {resultTypes:['violations']})")
            bad = [v for v in res["violations"] if v["impact"] in ("serious", "critical")]
            for v in res["violations"]:
                print(f"  axe {v['impact']}: {v['id']} ({len(v['nodes'])}) {v['help']}")
            check(not bad, "no serious or critical accessibility issues (axe-core)")
        if shots:
            pg.screenshot(path=f"{shots}/desktop.png", full_page=True)

        # Mobile width + shared link restore
        pg.set_viewport_size({"width": 390, "height": 844})
        pg.goto("about:blank"); pg.goto(BASE + "#tract=42101000500")
        pg.wait_for_function("() => !document.querySelector('#blockFull').hidden", timeout=15000)
        check(not pg.evaluate("document.documentElement.scrollWidth > innerWidth"), "no sideways scroll on a phone")
        check("tract 5" in pg.inner_text("#blockTitle"), "shared link restores the block")
        if shots:
            pg.screenshot(path=f"{shots}/mobile.png")
        check(not errs, f"no JavaScript errors {errs if errs else ''}")
        b.close()

        # City data outage: page must fail soft
        b = p.chromium.launch(**launch); pg = b.new_page(); errs2 = []
        pg.on("pageerror", lambda e: errs2.append(str(e)))
        pg.route("**/*", lambda r: r.abort() if "heat_vulnerability" in r.request.url else route(r))
        pg.goto(BASE); pg.wait_for_timeout(1500)
        check(pg.get_attribute("#st-hvi", "data-state") == "err", "outage shows in the status bar")
        pg.fill("#addr", "x"); pg.click("#finder button[type=submit]"); pg.wait_for_timeout(500)
        check("didn't load" in pg.inner_text("#finderStatus"), "address search explains the outage")
        check(not errs2, "no JavaScript errors during an outage")
        b.close()

        # Census snapshot missing (e.g. before the first refresh): heat data still works
        b = p.chromium.launch(**launch); pg = b.new_page(); errs3 = []
        pg.on("pageerror", lambda e: errs3.append(str(e)))
        pg.route("**/*", lambda r: r.fulfill(status=404, body="") if "/data/acs-" in r.request.url else route(r))
        pg.goto(BASE); pg.wait_for_function("() => document.querySelector('#st-acs').dataset.state!=='loading'", timeout=15000)
        check(pg.get_attribute("#st-acs", "data-state") == "err" and pg.get_attribute("#st-hvi", "data-state") == "ok",
              "missing Census snapshot fails soft; heat data still loads")
        check("didn't load" in pg.inner_text("#tourStage"), "tour explains missing Census data")
        check(not errs3, "no JavaScript errors without Census data")
        b.close()
    httpd.shutdown()
    print(f"\n{'FAILED: ' + str(len(failures)) if failures else 'ALL PASSED'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
