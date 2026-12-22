"""Builds the three home page concepts.

Each src/<name>.html holds only the page middle (between header and footer)
plus a <style> block. This script wraps it in the shared shell copied from
tjmhss.in (same header, nav, map and footer), so the concepts stay in step.

Run: python tools/build.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://tjmhss.in"

CONCEPTS = [
    ("1-sunny-classroom", "Option 1 · Sunny Classroom"),
    ("2-campus-story", "Option 2 · Campus Story"),
    ("3-playful-notebook", "Option 3 · Playful Notebook"),
    ("4-bright-and-bold", "Option 4 · Bright and Bold"),
    ("5-clean-and-colourful", "Option 5 · Clean and Colourful"),
]

NAV = [
    ("Home", "/"), ("About Us", "/aboutus"), ("Admission", "/admission"),
    ("Student Life@TJ", "/programs"), ("Beyond Academics", "/academics"),
    ("Staff Directory", "/staffdirectory"), ("Gallery", "/gallery"),
    ("Alumni", "/alumni"), ("Career", "/career"), ("Contact", "/contact"),
]
FOOT = [
    ("Home", "/"), ("About Us", "/aboutus"), ("Student Life@TJ", "/programs"),
    ("Beyond Academics", "/academics"), ("Gallery", "/gallery"),
    ("Contact", "/contact"), ("Parent Guides", "/guide/Home"),
]


def page(slug, label, body, extra_head):
    others = " ".join(
        f'<a href="../{s}/">{l.split(" · ")[1]}</a>' for s, l in CONCEPTS if s != slug and (s[0] in "45") == (slug[0] in "45")
    )
    nav = "".join(
        f'<a href="{SITE}{h}"{" class=\"on\"" if t == "Home" else ""}>{t}</a>' for t, h in NAV
    )
    i = [c[0] for c in CONCEPTS].index(slug) + 1
    pdf = f"TJMHSS-home-option-{i}-" + label.split(" · ")[1].replace(" ", "-") + ".pdf"
    foot = "".join(f'<a href="{SITE}{h}">{t}</a>' for t, h in FOOT)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{label} | TJMHSS home page concept</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@300..700&family=Caveat:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../shared/site.css">
{extra_head}
</head>
<body>
<div class="concept-bar">Home page concept for TJMHSS: {label} (preview only, not the live site) <a href="../">All options</a> {others} <a href="../{pdf}" download>Download this PDF</a></div>
<header class="site-header">
  <div class="bar">
    <a class="logo" href="{SITE}/"><img src="../assets/site/logo.png" alt="TJMHSS and VLBJ Trust logo" width="172" height="72"></a>
    <nav id="nav">{nav}</nav>
    <a class="btn-enquire" href="{SITE}/contact">Enquire Now</a>
    <button class="menu-btn" aria-label="Menu" onclick="document.getElementById('nav').classList.toggle('open')"><span></span><span></span><span></span></button>
  </div>
</header>
<main>
{body}
</main>
<iframe class="map" title="TJMHSS on Google Maps" referrerpolicy="no-referrer-when-downgrade" allowfullscreen
  src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3916.982552945606!2d77.1918132544043!3d10.964689253561488!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x3ba8534d2a110443%3A0x405bbf9c7d1ba521!2sThiru%20Janarthana%20Matriculation%20Higher%20Secondary%20School!5e0!3m2!1sen!2sin!4v1775287287404!5m2!1sen!2sin"></iframe>
<footer class="site-footer">
  <div class="card"><img src="../assets/site/logo.png" alt="TJMHSS and VLBJ Trust"></div>
  <div class="links">{foot}</div>
  <div class="copy">&copy; 2026 TJMHSS. All Rights Reserved. Powered by MI Media Labs</div>
</footer>
</body>
</html>
"""


def main():
    for slug, label in CONCEPTS:
        src = (ROOT / "src" / f"{slug}.html").read_text(encoding="utf-8")
        head, _, body = src.partition("<!--BODY-->")
        out = ROOT / slug / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(slug, label, body.strip(), head.strip()), encoding="utf-8")
        print("built", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
