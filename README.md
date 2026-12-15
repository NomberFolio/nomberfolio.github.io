# NomberFax portfolio

Static site published with GitHub Pages from the repository root: https://nomberfolio.github.io/

## Map events (`D.map` in `data.js`)

The interactive map on the home page and the **My Journey** page (`/journey/`) both read their events from `D.map`.

**Rule: every new event in `D.map` must have a permanent, unique `id`.**

- Give the new event an `id` when you add it, for example `"id": "2026-11-09-injectivefit21-a-21-day-fitness-challenge-final-day"`. Use lowercase letters, digits and hyphens.
- Never change or reuse an existing `id`. Shared links to events depend on it.
- The `id` must not depend on the event's position in the array. Renaming the event later is fine, because the `id` stays the same.
- Check the ids with: `python3 tools/check_ids.py`. It fails if an id is missing or duplicated.

## Tests

See `tests/README.md`.
