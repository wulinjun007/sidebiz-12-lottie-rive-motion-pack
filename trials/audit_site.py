# -*- coding: utf-8 -*-
"""Static checks for the generated site. Run from repo root: python3 trials/audit_site.py"""
from html.parser import HTMLParser
from pathlib import Path
from collections import Counter
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "research.html"]


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.hrefs = []
        self.srcs = []
        self.classes = Counter()
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag in ("a", "link") and "href" in a:
            self.hrefs.append(a["href"])
        if tag in ("script", "img", "source") and "src" in a:
            self.srcs.append(a["src"])
        if "class" in a:
            for c in a["class"].split():
                self.classes[c] += 1

    def handle_data(self, data):
        self.text.append(data)


def local_path(ref, page):
    ref = ref.split("#")[0].split("?")[0]
    if not ref or ref.startswith(("http:", "https:", "mailto:", "data:", "tel:")):
        return None
    return (ROOT / ref.lstrip("/")).resolve()


errors, infos = [], []
docs = {}
for page in PAGES:
    p = ROOT / page
    if not p.exists():
        errors.append(f"{page}: missing")
        continue
    raw = p.read_text(encoding="utf-8")
    d = Doc()
    d.feed(raw)
    docs[page] = (d, raw)
    dup = [k for k, v in Counter(d.ids).items() if v > 1]
    if dup:
        errors.append(f"{page}: duplicate ids {dup}")
    ids = set(d.ids)
    for h in d.hrefs:
        if h.startswith("#") and h != "#" and h[1:] not in ids:
            errors.append(f"{page}: unresolved anchor {h}")
        lp = local_path(h, page)
        if lp and not lp.exists():
            errors.append(f"{page}: missing local link target {h}")
    for s in d.srcs:
        lp = local_path(s, page)
        if lp and not lp.exists():
            errors.append(f"{page}: missing local src {s}")
    # inline style url() assets
    for m in re.findall(r"url\(([^)]+)\)", raw):
        u = m.strip("'\"")
        if u.startswith(("data:", "#", "%23")):
            continue
        lp = local_path(u, page)
        if lp and not lp.exists():
            errors.append(f"{page}: missing css url asset {u}")

idx, raw = docs["index.html"]
checks = {
    "motion cards": (idx.classes["motion-card"] - idx.classes["cta-tile"], 12),
    "repo items": (idx.classes["repo-item"], 20),
    "ref items": (idx.classes["ref-item"], 50),
    "design cards": (idx.classes["dcard"], 5),
    "kpis": (idx.classes["kpi"], 4),
    "trial cards": (idx.classes["trial-card"], 3),
    "global cards": (idx.classes["global-card"], 4),
    "note cards": (idx.classes["note-card"], 3),
    "pipeline steps": (idx.classes["pl-no"], 5),
    "ratio dots": (len(re.findall(r'<div class="ratio-dots"[^>]*>(.*?)</div>', raw, re.S)[0].split("<i")) - 1, 82),
}
for label, (got, want) in checks.items():
    if got != want:
        errors.append(f"index: {label} = {got}, expected {want}")
    else:
        infos.append(f"{label}: {got}")

for stale in ["（AI 生成）", "示意图（AI", "assets-data-", "diagrams/repo-", "孔版印刷"]:
    if stale in raw:
        errors.append(f"index: stale string still present: {stale}")

if "<img" in raw:
    errors.append("index: unexpected raster <img> element")

# external target rel
for page, (d, r) in docs.items():
    for m in re.finditer(r'<a\b[^>]*target="_blank"[^>]*>', r):
        if 'rel="noopener' not in m.group(0):
            errors.append(f"{page}: target=_blank without rel=noopener: {m.group(0)[:80]}")

print("\n".join(infos))
if errors:
    print("\nFAIL")
    print("\n".join("- " + e for e in errors))
    sys.exit(1)
print("\nPASS: 2 pages, anchors, local assets, counts, stale-copy scan, target=_blank rel")
