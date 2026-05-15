"""
build.py — Generate static HTML site from analyzed data.

Reads data/analyzed.json, injects into public/index.html template,
outputs to site/index.html for GitHub Pages deployment.
"""

import json
import os
import shutil
import sys

SRC_DIR = os.path.dirname(__file__)
ROOT_DIR = os.path.join(SRC_DIR, "..")
DATA_DIR = os.path.join(ROOT_DIR, "data")
PUBLIC_DIR = os.path.join(ROOT_DIR, "public")
SITE_DIR = os.path.join(ROOT_DIR, "site")


def main():
    analyzed_path = os.path.join(DATA_DIR, "analyzed.json")
    if not os.path.exists(analyzed_path):
        print(f"[BUILD] ERROR: {analyzed_path} not found. Run analyze.py first.")
        sys.exit(1)

    with open(analyzed_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Read HTML template
    template_path = os.path.join(PUBLIC_DIR, "index.html")
    with open(template_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Inject data
    data_json = json.dumps(data, ensure_ascii=False)
    html = html.replace("__SITE_DATA_PLACEHOLDER__", data_json)

    # Inject build time
    html = html.replace("__BUILD_TIME__", data.get("buildTime", "unknown"))

    # Inject summary
    html = html.replace("__SUMMARY__", data.get("summary", ""))

    # Inject stats
    html = html.replace("__STAT_TOKENS__", str(data.get("totalTokens", 0)))
    html = html.replace("__STAT_NAMES__", f"{data.get('totalNames', 0):,}")
    html = html.replace("__STAT_TRENDS__", str(len(data.get("stories", []))))

    # Write output
    os.makedirs(SITE_DIR, exist_ok=True)
    out_path = os.path.join(SITE_DIR, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[BUILD] Site built -> {out_path} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
