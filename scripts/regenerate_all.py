#!/usr/bin/env python3
"""Regenerate all contribution outputs from one shared dataset.

One command, one fetch, one set of figures: the Contribution City
SVGs, the Contribution Snake SVGs (dark and light), the README section
06 paragraph, and the fallback snapshot all come from the same
ContributionData object, so they cannot drift apart the way the README
(292) and the snake (294) did before.

When the fetch was live, the snapshot is rewritten from the same data,
so the fallback agrees with the shipped files. When the fetch fell back
to the snapshot, the snapshot is left untouched.

Each generator writes atomically and validates its SVG before
replacing the shipped file, so a failed run never corrupts an
existing asset.

Usage: python3 scripts/regenerate_all.py
Run from the signal-atlas directory, or from anywhere; paths are
resolved relative to this file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contribution_data
import generate_contribution_city as city
import generate_contribution_snake as snake
import sync_readme_stats as readme_sync


def main():
    data = contribution_data.load()
    dark = city.render(data, "dark")
    light = city.render(data, "light")
    contribution_data.write_atomic(
        city.OUT_DARK, dark, contribution_data.validate_svg
    )
    contribution_data.write_atomic(
        city.OUT_LIGHT, light, contribution_data.validate_svg
    )
    print("city: wrote %s and %s" % (city.OUT_DARK, city.OUT_LIGHT))
    snake_dark = snake.render(data, "dark")
    snake_light = snake.render(data, "light")
    contribution_data.write_atomic(
        snake.OUT_DARK, snake_dark, contribution_data.validate_svg
    )
    contribution_data.write_atomic(
        snake.OUT_LIGHT, snake_light, contribution_data.validate_svg
    )
    print("snake: wrote %s and %s" % (snake.OUT_DARK, snake.OUT_LIGHT))
    readme_sync.sync(data)
    if data.source == "live":
        contribution_data.write_snapshot(data)
        print("snapshot: refreshed from the same live data")
    else:
        print("snapshot: left untouched (source was snapshot)")
    print("figures used: %s" % data.summary())
    return data


if __name__ == "__main__":
    main()
