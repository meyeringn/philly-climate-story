# Philly Climate Story

[![A row of brick Philadelphia rowhouses with glowing amber windows under the headline: Every block has a climate story.](assets/og.png)](https://meyeringn.github.io/philly-climate-story/)

**Every block has a climate story. Find yours, then tell City Council.**

Philly Climate Story is a free, open-source civic tool for Philadelphia. Put in an address, and your block turns into a rowhouse. Lit windows show the City's heat vulnerability ranking, water at the marble steps shows the FEMA flood zone, and rows of doors and neighbors show how many households have no car and how many residents are Disabled. A citywide map, a sortable table and a live "overlap" grid show where these burdens pile up. A letter builder then turns your block's numbers into a cited note to your district Councilmember.

👉 **Live:** [meyeringn.github.io/philly-climate-story](https://meyeringn.github.io/philly-climate-story/)

## What it does
- 🏠 **Your block's story:** address search, "use my location," or click the map
- 🏘️ **Real neighborhood names:** Hunting Park, not "tract 200," everywhere on the page
- 🧭 **Two blocks, one city:** a guided tour of the city's extremes, picked live from the data
- 🗺️ **Citywide map:** heat vulnerability, Disabled residents, homes without a car and lower income by census tract, plus a FEMA flood-zone overlay
- 📊 **The overlap:** a quartile grid, worked out live, showing how often the most heat-vulnerable tracts are also the ones with the most Disabled residents, car-free homes or lower incomes
- ✉️ **Tell City Council:** a cited letter built in your browser from your block's data, with no AI and no account
- ♿ **Accessible by design:** keyboard-operable, table alternative to the map, Atkinson Hyperlegible type, WCAG 2.2 AA contrast, reduced-motion support

## Data
City of Philadelphia Heat Vulnerability Index · FEMA National Flood Hazard Layer · U.S. Census ACS (2015–2019 citywide, 2020–2024 for a searched block) · City Council Districts (2024) · Philadelphia Neighborhoods (Abaca Labs, CC BY 4.0) · OpenStreetMap Nominatim. City, FEMA and neighborhood data are fetched live. Census numbers are refreshed into `data/` by a GitHub Action, because the Census API needs a key and keys never go in the website. See **[DATA.md](DATA.md)** for methods, limits and how to refresh.

## Quality checks
Every pull request runs `tests/smoke.py` on GitHub Actions. It serves the site, swaps every outside data source for small fake fixtures, clicks through search, map, table, tour and letter, runs an axe-core accessibility scan, checks a phone-width screen and a data outage, and fails on any JavaScript error. It also checks that no API keys slipped into the code. Run it yourself with `pip install playwright && python -m playwright install chromium && python tests/smoke.py`.

## Built with
Plain HTML, CSS and JavaScript in one file, with [Leaflet](https://leafletjs.com/) 1.9.4 vendored in `vendor/`. There's no build step: edit `index.html` and push.

## Publishing on GitHub Pages
Settings → Pages → Build and deployment → Source: **Deploy from a branch** → Branch: **main** / **(root)** → Save. The site appears at the link above within a few minutes.

## Contributing
Ideas, corrections and data fixes are welcome via [issues](https://github.com/meyeringn/philly-climate-story/issues). AI-assisted contributors: read **[CLAUDE.md](CLAUDE.md)** first.

## Part of the Vibe Coding for Climate Justice portfolio
See also: [CanopyWatch](https://meyeringn.github.io/canopy-watch/) · [FloodRisk Philly](https://meyeringn.github.io/floodrisk-philly/) · [VitalGrid](https://meyeringn.github.io/vitalgrid/) · [ClimateRefuge Philly](https://meyeringn.github.io/climate-refuge-philly/)

---

*Built by Nico Meyering, a Disabled transit rider, civic technologist and proud Philadelphian. Independent community tool, not an official City product.*
