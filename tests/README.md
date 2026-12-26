# Regression tests (Playwright)

These tests are for local development only. They are not part of the published site.

## Setup (once)

```bash
pip install playwright
python -m playwright install chromium      # or use an installed Chrome via CHROME_PATH
```

## Run everything

```bash
python3 tests/run_all.py
```

`run_all.py` first runs `tools/check_ids.py`, which checks that every event in `D.map` has a unique `id`.
It then starts a local static server for the repository root and runs every suite.
It prints the PASS/FAIL counts for each suite and exits with 1 if anything failed.

To test an already running server instead:

```bash
SITE_URL=http://127.0.0.1:8000 python3 tests/run_all.py
```

To use a specific browser: `CHROME_PATH=/usr/bin/google-chrome python3 tests/run_all.py`.

A single suite can also be run directly, for example `python3 tests/t54.py`. It needs a server at `SITE_URL` (default `http://127.0.0.1:8091`).

## Suites

| File | Covers |
|---|---|
| `test2.py` | My Journey: ordering of all events, filters, jump to year, mini timeline, neighbour click, swipe, mode switching keeps the event, deep links, video in card |
| `test3.py` | Original map regression, the map button and Back to map, overflow on other pages, reduced motion |
| `t53.py` | Permanent ids, legacy links, `?e=`, New Year filter, Story HUD buttons, focus and hidden modes, copy failure, map <-> journey links |
| `t53b.py` | Small phones (320/360/390/1440): long descriptions and several buttons; Tab skips inactive cards; synthetic 100/200-event mini timeline (test-only data injection) |
| `t53c.py` | Links still resolve after an event is renamed; map `?e=` behaviour |
| `t54.py` | Story progress bar visibility and movement; Back to map follows the current event (scroll, arrows, keys, wheel, swipe, timeline, mode switch, filters, empty result, deep link); sticky HUD "Interactive" button keyboard access |
| `t55.py` | INJ Playground integration: hero founder badge composition, anchor scroll offset and reduced motion, Experience project block and public links, About link, Journey event on the map and in both modes, Milestone filter, responsive layout and privacy |
