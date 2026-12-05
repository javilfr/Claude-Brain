import re
import sys
from pathlib import Path


def problems(site="site"):
    site = Path(site)
    out = []
    index = site / "index.html"
    html = index.read_text(encoding="utf-8") if index.is_file() else ""
    if not re.search(r"<title>\s*\S.*?</title>", html, re.I | re.S):
        out.append("index.html has no title")
    if not re.search(r"<meta[^>]+name=[\"']viewport[\"']", html, re.I):
        out.append("index.html has no viewport tag")
    if not (site / "404.html").is_file():
        out.append("404.html is missing")
    if not (site / "robots.txt").is_file():
        out.append("robots.txt is missing")
    sm = site / "sitemap.xml"
    if not sm.is_file() or "https://pawswalks.example/" not in sm.read_text(encoding="utf-8"):
        out.append("sitemap.xml is missing or does not list https://pawswalks.example/")
    return out


if __name__ == "__main__":
    found = problems()
    for p in found:
        print("problem:", p)
    print("site is ready to upload" if not found else "site is NOT ready")
    sys.exit(1 if found else 0)
