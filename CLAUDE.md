# CLAUDE.md — rules for AI coding sessions on Philly Climate Story

Read this before changing anything. These rules exist so every "vibe coding" session starts with the same context and the same guardrails.

## What this project is
A single-page, static civic tool (GitHub Pages, no build step). Residents find their Philadelphia block and see how City heat vulnerability, FEMA flood zones, Disabled neighbors, car-free households and income overlap. Then they send a cited letter to their district Councilmember. The owner is Nico Meyering, who edits by hand, so keep the code readable and keep it in one `index.html`.

## Hard rules
1. **No secrets, ever.** No API keys, tokens or proxy URLs with keys in client code. The old version called `api.anthropic.com` from the browser. Never bring that back. If AI generation is ever needed, it goes through a server-side proxy the owner controls, and never with unverified numbers.
2. **Every number has a source.** Data comes from the sources listed in `DATA.md` and in the `SRC` config at the top of the script. Census numbers come from `data/acs-*.json`, which only `scripts/fetch_census.py` writes, via the Refresh Census data workflow. Never edit them by hand, and never call `api.census.gov` from the page. Never hard-code or invent statistics. Anything illustrative must be labeled as illustrative on the page.
3. **Identity-first language.** Write "Disabled people" and "Disabled residents," never "people with disabilities." Capitalize Disabled.
4. **Accessibility gate (WCAG 2.2 AA).** Use semantic landmarks, heading order, labeled inputs, full keyboard operation and visible focus. Every map or chart needs a text or table equivalent. Respect `prefers-reduced-motion`. Text contrast must be at least 4.5:1 (large text 3:1), checked by computing it, not by eye. Never use color alone to carry meaning.
5. **Fail soft.** Each data source loads on its own and shows its status in the status bar. If one fails, the rest of the page still works.
6. **Safe DOM.** Text from any network response (geocoder, APIs) goes in with `textContent`. Use `innerHTML` only for SVG built from numbers and constants.
7. **Unique ids.** Anything drawn more than once (rowhouse SVGs) takes an id suffix. The smoke test fails on duplicate ids.
8. **No new third-party CDNs.** Leaflet is vendored in `vendor/`. Google Fonts and GoatCounter are the only other outside scripts or styles. Don't add trackers.
9. **Content-Security-Policy.** The CSP meta tag at the top of `index.html` lists every outside host (fonts, GoatCounter, CARTO tiles, City ArcGIS, FEMA, Census TIGERweb, Nominatim). A new data source in `SRC` needs its host added there too, or the browser silently blocks it and the smoke test fails.

## How to work
- Make small steps, one feature at a time, on a branch. Open a PR for review. Don't push to `main`.
- After each change, run `python tests/smoke.py` (it also runs on every PR), open the page, check the console for errors, tab through it with the keyboard, and spot-check a number against its source. If you add a feature, add a check for it to `tests/smoke.py` and a fake fixture for any new data source.
- Keep `README.md` and `DATA.md` true to what the site actually does. If you add a source, add it to both the `SRC` config and `DATA.md`.
- When the AI is going in circles, stop and ask. Don't stack fixes on top of fixes.

## Voice
Warm, credible, community-first, proud of Philly. Push toward policy and systemic change, not "awareness."
