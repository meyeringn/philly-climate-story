"""Download the Census figures Philly Climate Story uses into data/*.json.

The Census API now requires a (free) key on every request, and keys must never
ship in the website itself. So GitHub Actions runs this script with the key
stored as the repository secret CENSUS_API_KEY, and the site reads the saved
files. Run it yourself with:  CENSUS_API_KEY=... python scripts/fetch_census.py

Variables (same for both releases, labels checked on api.census.gov):
  S1810_C03_001E  Percent with a disability, civilian noninstitutionalized population
  S1901_C01_012E  Median household income (dollars)
  DP04_0058PE     Percent of occupied housing units with no vehicle available
"""
import datetime, json, os, sys, urllib.parse, urllib.request
from pathlib import Path

KEY = os.environ.get("CENSUS_API_KEY", "").strip()
OUT = Path(__file__).resolve().parent.parent / "data"
RELEASES = [  # (year, label, file, note)
    (2019, "2015–2019", "acs-2015-2019.json", "2010 census tracts, matching the City's Heat Vulnerability Index"),
    (2024, "2020–2024", "acs-2020-2024.json", "2020 census tracts, used for a searched address"),
]
GEO = {"for": "tract:*", "in": "state:42 county:101"}  # Philadelphia County, PA


def get(year, dataset, variables):
    q = urllib.parse.urlencode({"get": ",".join(variables), **GEO, "key": KEY})
    url = f"https://api.census.gov/data/{year}/acs/acs5/{dataset}?{q}"
    with urllib.request.urlopen(url, timeout=60) as r:
        body = r.read().decode()
    try:
        rows = json.loads(body)
    except json.JSONDecodeError:
        sys.exit(f"Census API did not return data for {year} {dataset}. First 200 characters:\n{body[:200]}")
    head = rows[0]
    out = {}
    for row in rows[1:]:
        rec = dict(zip(head, row))
        out[rec["state"] + rec["county"] + rec["tract"]] = rec
    return out


def num(v):
    """ACS uses large negative numbers (e.g. -666666666) to mean 'no estimate'."""
    try:
        n = float(v)
    except (TypeError, ValueError):
        return None
    return None if n < 0 else (round(n, 1) if n < 1000 else int(n))


def main():
    if not KEY:
        sys.exit("Set CENSUS_API_KEY (free at https://api.census.gov/data/key_signup.html).")
    OUT.mkdir(exist_ok=True)
    for year, label, fname, note in RELEASES:
        sub = get(year, "subject", ["S1810_C03_001E", "S1901_C01_012E"])
        prof = get(year, "profile", ["DP04_0058PE"])
        tracts = {g: [num(sub[g]["S1810_C03_001E"]), num(sub[g]["S1901_C01_012E"]),
                      num(prof.get(g, {}).get("DP04_0058PE"))] for g in sorted(sub)}
        if len(tracts) < 300:
            sys.exit(f"Only {len(tracts)} tracts came back for {label}; refusing to save a partial file.")
        doc = {
            "source": f"U.S. Census Bureau, American Community Survey 5-year estimates {label} (tables S1810, S1901, DP04)",
            "geography": f"Philadelphia County census tracts ({note})",
            "fields": ["percent_disabled", "median_household_income", "percent_homes_no_vehicle"],
            "retrieved": datetime.date.today().isoformat(),
            "tracts": tracts,
        }
        # One tract per line, and "retrieved" on its own line, so git diffs stay readable and the
        # workflow can tell a real data change from a new retrieval date.
        lines = ["{"] + [f'  {json.dumps(k)}: {json.dumps(doc[k], ensure_ascii=False)},' for k in ("source", "geography", "fields", "retrieved")]
        lines.append('  "tracts": {')
        lines += [f'    "{g}": {json.dumps(v)}' + ("," if i < len(tracts) - 1 else "") for i, (g, v) in enumerate(tracts.items())]
        lines += ["  }", "}"]
        path = OUT / fname
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Saved {len(tracts)} tracts to {path.relative_to(OUT.parent)}")


if __name__ == "__main__":
    main()
