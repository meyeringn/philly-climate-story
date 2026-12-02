# Accessibility Statement: Philly Climate Story

I'm a Disabled civic technologist, and I build Philly Climate Story with Disabled people as the primary user, not an afterthought. This page says what has been tested, what I know still needs work, and how to tell me about a barrier.

**Live site:** https://meyeringn.github.io/philly-climate-story/

## Target

Philly Climate Story aims to meet the **Web Content Accessibility Guidelines (WCAG) 2.2, Level AA**.

## How it's tested

- **On every pull request:** `tests/smoke.py` serves the site with fake data, clicks through search, the map, the table and the letter builder, fails on any JavaScript error or duplicate id, and runs an axe-core scan that fails on serious or critical issues ([quality workflow](https://github.com/meyeringn/philly-climate-story/actions/workflows/quality.yml)).
- **Automated, every week:** the portfolio's weekly check scans this tool with axe-core against WCAG 2.1 A and AA rules. [See the latest results](https://github.com/meyeringn/meyeringn.github.io/actions/workflows/accessibility-check.yml).
- **By design:** every map layer has a table equivalent, the page works by keyboard, and it respects your device's "reduce motion" setting.
- **Manual review:** not yet completed. Planned: keyboard-only use, NVDA and VoiceOver screen readers, and 200% zoom on a phone-width screen.

Automated tools catch only some barriers. Until the manual review is done, please treat this tool as tested by machine, not yet by people.

## Known issues

| Issue | Who it affects | Workaround | Status |
| --- | --- | --- | --- |
| The map itself is hard to use with a screen reader. | Screen reader users | Use the tract table and the address search, which show the same numbers. | By design |
| When an outside data service is down, its layer is missing until it recovers. | Everyone | The status bar says which source failed; the rest of the page still works. | By design |

## Report a barrier

If something doesn't work for you, I want to know.

- [Open an issue](https://github.com/meyeringn/philly-climate-story/issues/new?title=Accessibility%20barrier) (requires a free GitHub account), or
- Email meyeringn@gmail.com with "Accessibility" in the subject line.

Please describe what you were trying to do, what happened, and what device, browser, or assistive technology you use. I aim to reply within 5 business days.

**Last updated:** December 2026
