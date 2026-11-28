# Data sources and methods

Most data is fetched live in the visitor's browser when the page loads. The exception is the Census numbers. The Census API now requires a key on every request, and keys never go in the website, so a GitHub Action (`.github/workflows/refresh-census.yml`) downloads them into `data/acs-2015-2019.json` and `data/acs-2020-2024.json` using the `CENSUS_API_KEY` repository secret. It runs on demand and every quarter. Each file records the date it was retrieved. Nothing is hard-coded by hand, and nothing a visitor types is sent to a server we run.

| What the page shows | Source | How it's used |
|---|---|---|
| Heat vulnerability | City of Philadelphia, [Heat Vulnerability by Census Tract](https://opendataphilly.org/datasets/heat-vulnerability-by-census-tract/) (ArcGIS FeatureServer `heat_vulnerability_ct`), fields `hvi_score`, `hei_score`, `hsi_score`, `year` | Turned into a **percentile rank (1–99) among Philadelphia tracts**, so people don't have to interpret the raw standardized scores. |
| Flood zone at a point | FEMA [National Flood Hazard Layer](https://www.fema.gov/flood-maps/national-flood-hazard-layer), MapServer layer 28 (Flood Hazard Zones): `FLD_ZONE`, `ZONE_SUBTY`, `SFHA_TF` | Checked only at the exact point someone searches or clicks. **High** = Special Flood Hazard Area (A/V zones, 1% annual chance). **Moderate** = Zone X shaded (0.2% annual chance). **Minimal** = everything else. The map overlay is FEMA's own rendered image. |
| Disabled residents | Census ACS 5-year 2015–2019, `S1810_C03_001E` (percent with a disability, civilian noninstitutionalized population) | Percent by tract. |
| Homes without a car | Census ACS 5-year 2015–2019, `DP04_0058PE` (percent of occupied housing units with no vehicle available) | Percent by tract. Stands in for transit dependence. |
| Median household income | Census ACS 5-year 2015–2019, `S1901_C01_012E` | Dollars by tract. The "lower income" map layer sorts it low-to-high. |
| Council district | City of Philadelphia, [Council Districts 2024](https://opendataphilly.org/datasets/city-council-districts/), field `district` | Point-in-polygon lookup. Councilmember names are a small hand-kept table in `index.html` (`COUNCIL`), current as of November 2026. |
| Neighborhood names | [Philadelphia Neighborhoods](https://opendataphilly.org/datasets/philadelphia-neighborhoods/), Abaca Labs (formerly Azavea), CC BY 4.0, stored in `data/neighborhoods.geojson` (see `data/LICENSE-neighborhoods.txt`) | Each tract is labeled with the neighborhood covering most of it, found by sampling a 7×7 grid of points inside the tract. A second name is added when it covers at least 30%. A searched address gets the exact neighborhood it falls in. Philadelphia has no official neighborhood map, so these are best-fit labels. |
| Newer figures for a searched block | Census [TIGERweb](https://tigerweb.geo.census.gov/) 2020 tracts (`Tracts_Blocks/MapServer/10`, live, no key needed), then that tract's row in the ACS 5-year **2020–2024** snapshot (same three variables) | Used only for the exact point someone searches or clicks, and shown with its years next to the older 2015–2019 figure. |
| Address search | OpenStreetMap [Nominatim](https://nominatim.openstreetmap.org/), bounded to Philadelphia | Runs only when someone presses "Find my block," per Nominatim's usage policy (no autocomplete). |

## Why the map uses ACS 2015–2019 when newer numbers exist
The City's heat index uses **2010 census tract boundaries** (`geoid10`). ACS releases from 2020 onward use 2020 tract boundaries, which don't line up one-to-one with the 2010 ones. Using 2015–2019 for the map, table, overlap grid and tour keeps every number there describing the same piece of ground. For a searched address, the page also looks up that spot's 2020 tract and shows 2020–2024 figures with their years, so residents get the freshest numbers for their own block. **Upgrade path:** when the City republishes the heat index on 2020 tracts, change the year in `SRC.acsSubject` and `SRC.acsProfile` and the join keeps working.

## "The overlap" grid
For the tracts that have both measures, each tract is sorted into quarters (quartiles) on heat vulnerability and on the comparison measure, and the tracts in each cell are counted. The headline compares the share of top-heat tracts that are also top-quarter on the other measure against the 25% you'd expect if the two were unrelated. This is a description of where burdens pile up, not proof of what causes them.

## What this tool can't tell you
- **Census estimates have margins of error**, and they're wide for small tracts. Treat one tract's figures as approximate.
- **The heat index is tract-level.** Conditions vary block to block, so a cool tract can still have a scorching block.
- **The FEMA flood maps leave out heavy-rain basement and street flooding**, which is a big part of Philly's flood risk, and some maps are years old. "Minimal" doesn't mean "never floods." See [FloodRisk Philly](https://meyeringn.github.io/floodrisk-philly/) for renter-focused detail.
- **Field meanings to confirm with the City:** we read `hei_score` as the heat exposure component and `hsi_score` as the heat sensitivity component, with higher scores meaning more vulnerable. The City's metadata page doesn't document the fields in plain text. If the City says otherwise, the percentiles flip and `loadHVI()` needs a one-line change.

## Why EPA EJScreen is gone
The earlier version of this README cited EPA EJScreen. EPA took EJScreen offline in February 2025, and only community-run copies are left (Public Environmental Data Partners). This version uses City and Census sources that are still officially published.

## "Two blocks, one city" tour
The tour's stops are picked from the data every time the page loads, leaving out park and institutional tracts (numbers starting with 98) and tracts missing data: (1) the most and least heat-vulnerable tracts; (2) the tract with the highest Disabled share among the most heat-vulnerable quarter; (3) the tract with the highest share of car-free homes among that same quarter. "Philly's middle tract" isn't a real place. It's the median of each measure across all tracts, used as a yardstick.

## Refreshing the Census numbers
1. Get a free key at https://api.census.gov/data/key_signup.html. It arrives by email, and you activate it from the link.
2. In GitHub, open the repo's Settings → Secrets and variables → Actions → New repository secret. Name it `CENSUS_API_KEY` and paste the key as its value.
3. Actions tab → **Refresh Census data** → **Run workflow**. In about a minute, it commits the two `data/acs-*.json` files and the site starts using them.
