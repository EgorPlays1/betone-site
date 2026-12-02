#!/usr/bin/env python3
"""How many times each Betone package was downloaded, from GitHub.

    python3 tools/downloads.py

GitHub counts every download of a release file: the Download buttons on
the site and the one-click updates in the app alike. Our own test
downloads are in there too. Nothing is collected beyond that count.

Uses the GitHub CLI (`gh`) if it is signed in, else the public API.
"""

import json
import shutil
import subprocess
import urllib.request

REPO = "EgorPlays1/betone-site"
PLATFORMS = [("Mac", "mac.zip"), ("Windows", "windows.zip"), ("Android", ".apk")]


def releases():
    if shutil.which("gh"):
        # One release per line, over every page.
        run = subprocess.run(["gh", "api", "--paginate", f"repos/{REPO}/releases", "--jq", ".[] | tojson"], capture_output=True, text=True)
        if run.returncode == 0:
            return [json.loads(line) for line in run.stdout.splitlines() if line.strip()]
    with urllib.request.urlopen(f"https://api.github.com/repos/{REPO}/releases?per_page=100") as answer:
        return json.load(answer)


def main():
    rows = []
    for release in releases():
        if release.get("draft"):
            continue
        counts = [0] * len(PLATFORMS)
        for asset in release["assets"]:
            name = asset["name"]
            if name.endswith(".sig"):
                continue
            for index, (_, ending) in enumerate(PLATFORMS):
                if name.endswith(ending):
                    counts[index] += asset["download_count"]
        rows.append((release["tag_name"], release["published_at"][:10], counts))

    names = [name for name, _ in PLATFORMS]
    print(f"{'Version':<9}{'Date':<12}" + "".join(f"{name:>9}" for name in names) + f"{'All':>8}")
    totals = [0] * len(PLATFORMS)
    for tag, date, counts in rows:
        totals = [a + b for a, b in zip(totals, counts)]
        print(f"{tag:<9}{date:<12}" + "".join(f"{n:>9}" for n in counts) + f"{sum(counts):>8}")
    print("-" * (21 + 9 * len(PLATFORMS) + 8))
    print(f"{'All':<21}" + "".join(f"{n:>9}" for n in totals) + f"{sum(totals):>8}")


if __name__ == "__main__":
    main()
