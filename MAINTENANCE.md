# Maintenance

This repository is the GitHub profile README for **joshwilsonwill-boop**. GitHub shows the `README.md` in a public repository named exactly after the account, so keep the repository name unchanged.

## Files

- `README.md`: the profile page. Sections are marked with `<!-- EDIT: ... -->` comments.
- `assets/hero.svg`: 1280 x 360 hero banner. Name, tagline, and three identity chips.
- `assets/status.svg`: 1280 x 64 status strip. Four short facts, separated by lime dots.
- `assets/architecture.svg`: 1280 x 300 simplified Prometheus Studio flow diagram.
- `.github/workflows/snake.yml`: daily workflow that builds the contribution snake.

## SVG assets

All three SVGs are self-contained. They use no external fonts, images, or JavaScript, and they use the system font stack so they render the same on GitHub.

Colours:

- Background: `#0E1113`
- Card background: `#161B1F`
- Border: `#23282D`
- Text: `#EDEDE8`
- Muted text: `#8A9199`
- Accent: `#B5E61D`

To edit an SVG, change the text or colours in the file, commit, and check the profile. Keep text short so it does not overflow the fixed canvas. After editing, validate the file with `python3 -c "import xml.etree.ElementTree as ET; ET.parse('assets/hero.svg')"`, using the matching filename.

## Editing README sections

- Hero: replace `assets/hero.svg`, keep the filename. Edit the alt text in `README.md` if the wording changes.
- Terminal intro: edit the fenced text block. Keep it to four lines.
- Projects: copy one table cell in the projects table, then change the name, link, description, tech line, and status line. Keep descriptions to one sentence and use verified links only.
- Architecture: edit `assets/architecture.svg`. The caption in `README.md` says the diagram is simplified, keep that wording.
- Technology ecosystem: edit the Markdown table. Add a technology only if it is used in real work, and add a row only if a new category is needed.
- GitHub activity: the stats cards use `github-readme-stats` with the colours above. If that service is down, the rest of the profile still renders.
- Currently exploring: edit the bullet list. Keep it to six items or fewer.
- Contact: keep links to verified profiles only.

## Contribution snake workflow

`.github/workflows/snake.yml` runs daily at 00:00 UTC and can also be run manually from the Actions tab. It uses `Platane/snk@v3` to build `github-contribution-grid-snake.svg` and `github-contribution-grid-snake-dark.svg`, then pushes them to the `output` branch.

The snake image in `README.md` loads from that branch, so it will not appear until the workflow has run at least once. After the first run, check the profile to confirm it loads.

## Publishing checklist

1. Create a public repository named exactly `joshwilsonwill-boop`.
2. Copy all files in this folder into it, keeping the same paths.
3. Commit and push to the default branch.
4. Run the snake workflow once from the Actions tab.
5. Open https://github.com/joshwilsonwill-boop and check the hero, status strip, project table, diagram, stats, and snake.
