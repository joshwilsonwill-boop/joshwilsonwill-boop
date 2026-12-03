# SIGNAL ATLAS / REV 02 - Maintenance guide

## Palette

- Background: `#0A0D0C`
- Accent lime: `#B5E61D`, used deliberately, twice-ish per asset, never everything glowing
- Pale electric green: `#D8F7A0`, sparingly
- Text: `#E9EBE6`, secondary text: `#858D87`
- Lines and borders: `#23282D`
- Light variants: background `#F2F4EF`, ink `#101613`, muted `#5C665F`, same lime accent

## Files

- `README.md` - Swiss layout, numbered sections 01 to 08. Editable sections are marked with HTML comments, for example `<!-- EDIT: field-notes -->`.
- `assets/hero-dark.svg` and `assets/hero-light.svg` - Aurora Signal hero, 1280x420. One filter-heavy asset only: the aurora uses feTurbulence plus feDisplacementMap, with slow SMIL animation.
- `assets/blueprint-prometheus.svg` - Prometheus pipeline schematic, 1280x520. The hand-wobble filter applies to linework only, never to text.
- `assets/technology-constellation.svg` - Technology constellation, 1280x560. Labels are static for legibility. Only the orbit rings rotate, slowly, and the centre node pulses.
- `assets/contribution-city-dark.svg` and `assets/contribution-city-light.svg` - Contribution City, 1280x480, generated from real data. Do not hand-edit the towers. Regenerate instead, see below.
- `assets/signature.svg` - Closing signature strip, 1280x120.
- `scripts/contribution-city-template.svg` - The city template. The generator reads this file, it does not duplicate its geometry.
- `scripts/generate_contribution_city.py` - Regenerates both city SVGs from the live public contribution calendar. Stdlib only, no token, no secrets.

## How to edit each SVG

Edit the SVG text directly in any text editor. Keep text inside the viewBox, keep the two type styles per asset (Georgia serif for big names, monospace for labels), and keep lime restrained. After editing, validate with a Python XML parser and render a PNG to check for collisions before committing.

## How to regenerate the city

Run `python3 scripts/generate_contribution_city.py` from the signal-atlas directory. It fetches https://github.com/users/joshwilsonwill-boop/contributions, parses data-date and data-level, sums levels per week, and rewrites both city SVGs. If the fetch fails it falls back to the verified Dec 3, 2026 snapshot embedded in the script, and says so in its output. This manual run is the permanent refresh path. The workflow is only a dormant alternative, see below.

## Billing lock and regeneration

GitHub Actions on this account is LOCKED for a billing issue, and billing will not be fixed, so do not wait on it. The shipped city SVGs are static files built from real Dec 3, 2026 data and are the contribution visualization, permanently, not a placeholder. Nothing in the README or the design depends on a workflow run ever happening. To refresh the city later, run the script manually, see "How to regenerate the city" above, and commit the rewritten SVGs. The "Contribution art" workflow stays in the build, fully working, as the regeneration path for whenever Actions becomes available. If that ever happens, run it once manually to confirm it works, then leave it on its weekly schedule (Mondays 05:17 UTC).

## What NOT to claim

- Do not label any Prometheus pipeline stage as shipped. Every node is tagged BUILDING, and the pipeline is in active development.
- Do not add fake stats, streaks, percentages, or achievements. Contribution numbers come from the generator only.
- Do not reintroduce third-party stats cards. The v1 README had a stale HTML comment claiming stats cards were generated live by github-readme-stats. That service returned 503 and the comment was wrong. Do not reintroduce it, or any stats card, without verifying the service is live first.
- Do not present every technology as an advanced skill. The constellation shows tools used, not skill levels.

## Known compromises

- The blueprint and constellation SVGs ship dark only. On a light GitHub theme they render as dark schematics, which is intentional for the blueprint look, but they do not flip like the hero and city do.
- The hero light variant uses a darkened lime (`#6E9B00`) for the WILSON name, because pure lime `#B5E61D` is unreadable on the light ground.
- The contribution skyline is honest about the data: mostly low towers, with the tallest cluster at the far right for the late November build season. Do not smooth it.
