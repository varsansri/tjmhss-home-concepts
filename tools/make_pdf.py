"""Builds TJMHSS-home-page-options.pdf from full-page screenshots.

Run tools/shoot.js first (with BASE set to the live GitHub Pages URL so the
Google map loads). Pages are A4 portrait at 150 dpi.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "_shots"
URL = "https://varsansri.github.io/tjmhss-home-concepts/"
W, H = 1240, 1754
NAVY, RED, MUTED = (14, 23, 52), (239, 68, 68), (91, 100, 116)
OPTS = [
    ("1-sunny-classroom", "Option 1", "Sunny Classroom",
     "Closest to today's page: same sections, bright photo collage, coloured stage cards, photo grid, light doodles."),
    ("2-campus-story", "Option 2", "Campus Story",
     "Photo first: full-width campus photo with toppers, big photo stories per stage, activities slider, Proud Moments wall."),
    ("3-playful-notebook", "Option 3", "Playful Notebook",
     "Most colourful: notebook paper, taped photo prints, hand-written notes, stage tabs, chalkboard Chairman's note."),
]
# Second round (22 Dec 2026), after the school's feedback and reference sites
NEW = [
    ("4-bright-and-bold", "Option 4", "Bright and Bold",
     "Strong school colours: smiling students cut out on a big yellow and red banner, one bold colour for each stage."),
    ("5-clean-and-colourful", "Option 5", "Clean and Colourful",
     "White and airy: round photos on soft colour shapes, a colourful activities grid and a gentle, friendly feel."),
]

# Third round: one design per reference site the school sent
REFS = [
    ("6-grand-campus", "Option 6", "Grand Campus",
     "Inspired by ssvm.school. Campus first. Big building photo, framed pictures, tidy cards for each stage, sorted photo gallery and questions parents ask."),
    ("7-warm-arches", "Option 7", "Warm Arches",
     "Inspired by ruhearlyyears.com. Warm orange bands, arch-shaped photos, cream pages, wavy lines and playful line shapes."),
    ("8-school-stories", "Option 8", "School Stories",
     "Inspired by manchestercbse.com. Full-screen photo stories that change, big calm headings, a framed wall of pride and sliding activity photos."),
    ("9-happy-circles", "Option 9", "Happy Circles",
     "Inspired by peepalprodigy.in. White and cheerful. Round photos on colour shapes, highlighted headings, tick lists and activity icons."),
    ("10-blue-and-gold", "Option 10", "Blue and Gold",
     "Inspired by agmglobalschool.com. Headline on the open sky, navy and gold cards, cut-corner photos and the smiling boys beside the questions."),
]


def font(size, bold=False):
    for name in (["arialbd.ttf"] if bold else ["arial.ttf"]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def wrap(draw, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def header(draw, left, right):
    draw.rectangle((0, 0, W, 70), fill=NAVY)
    draw.text((40, 22), left, font=font(24, True), fill="white")
    tw = draw.textlength(right, font=font(20))
    draw.text((W - 40 - tw, 25), right, font=font(20), fill=(201, 209, 227))


def cover(opts, title):
    pg = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(pg)
    d.rectangle((0, 0, W, 560), fill=NAVY)
    logo = Image.open(ROOT / "assets/site/logo.png").convert("RGBA")
    logo.thumbnail((360, 150))
    card = Image.new("RGB", (logo.width + 60, logo.height + 40), "white")
    card.paste(logo, (30, 20), logo)
    pg.paste(card, ((W - card.width) // 2, 80))
    t = title
    d.text(((W - d.textlength(t, font=font(56, True))) // 2, 300), t, font=font(56, True), fill="white")
    for i, line in enumerate(wrap(d, "Thiru Janarthana Matriculation Higher Secondary School, tjmhss.in. "
                                     "Only the home page changes; the menu, footer and fonts stay the same as the rest of the site.",
                                  font(26), 960)):
        d.text(((W - d.textlength(line, font=font(26))) // 2, 390 + i * 38), line, font=font(26), fill=(201, 209, 227))
    y = 620 if len(opts) < 4 else 595
    tx = 520 if len(opts) < 4 else 400
    for i, (slug, n, name, blurb) in enumerate(opts):
        th = Image.open(SHOTS / f"{slug}-desk.png").convert("RGB").crop((0, 34, 1366, 934))
        th.thumbnail((420, 300) if len(opts) < 4 else (300, 200))
        pg.paste(th, (60, y))
        d.rectangle((60, y, 60 + th.width, y + th.height), outline=(231, 233, 238), width=2)
        d.text((tx, y + 20), n.upper(), font=font(22, True), fill=RED)
        d.text((tx, y + 52), name, font=font(42, True), fill=NAVY)
        for j, line in enumerate(wrap(d, blurb, font(24), W - 60 - tx if tx == 400 else 640)):
            d.text((tx, y + 112 + j * 34), line, font=font(24), fill=MUTED)
        y += max(th.height, 186) + (50 if len(opts) < 4 else 14)
    d.text((60, H - 90), "View them live: " + URL, font=font(24, True), fill=NAVY)
    d.text((60, H - 55), "Prepared by MI Media Labs. Preview only, not the live site.", font=font(20), fill=MUTED)
    return pg


def desktop_pages(slug, n, name):
    shot = Image.open(SHOTS / f"{slug}-desk.png").convert("RGB")
    shot = shot.crop((0, 34, shot.width, shot.height))  # drop the preview strip
    scale = (W - 80) / shot.width
    shot = shot.resize((W - 80, int(shot.height * scale)), Image.LANCZOS)
    room = H - 70 - 60
    total = max(1, round(shot.height / room))
    if shot.height > total * room:  # shrink a little rather than add a near-empty page
        f = total * room / shot.height
        shot = shot.resize((int(shot.width * f), total * room), Image.LANCZOS)
    pages, y, k = [], 0, 1
    while y < shot.height:
        pg = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(pg)
        header(d, f"{n} · {name}", f"Computer view · page {k} of {total}")
        part = shot.crop((0, y, shot.width, min(shot.height, y + room)))
        pg.paste(part, ((W - part.width) // 2, 100))
        pages.append(pg)
        y += room
        k += 1
    return pages


def mobile_page(slug, n, name):
    m = Image.open(SHOTS / f"{slug}-mob.png").convert("RGB")
    m = m.crop((0, 60, m.width, m.height))
    for per_page in (4, 5, 6):  # fit the phone view on one page when possible
        cw = (W - 40 - 20 * (per_page - 1)) // per_page
        col_h = int((H - 140) * m.width / cw)
        cols = -(-m.height // col_h)
        if cols <= per_page:
            break
    out = []
    for start in range(0, cols, per_page):
        pg = Image.new("RGB", (W, H), (243, 245, 248))
        d = ImageDraw.Draw(pg)
        header(d, f"{n} · {name}", "Phone view")
        chunk = list(range(start, min(cols, start + per_page)))
        for i, c in enumerate(chunk):
            part = m.crop((0, c * col_h, m.width, min(m.height, (c + 1) * col_h)))
            sc = cw / part.width
            part = part.resize((cw, int(part.height * sc)), Image.LANCZOS)
            pg.paste(part, (20 + i * (cw + 20), 100))
        out.append(pg)
    return out


def option_cover(slug, n, name, blurb):
    pg = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(pg)
    d.rectangle((0, 0, W, 520), fill=NAVY)
    logo = Image.open(ROOT / "assets/site/logo.png").convert("RGBA")
    logo.thumbnail((360, 150))
    card = Image.new("RGB", (logo.width + 60, logo.height + 40), "white")
    card.paste(logo, (30, 20), logo)
    pg.paste(card, ((W - card.width) // 2, 70))
    for text, f, y, col in [("NEW HOME PAGE · " + n.upper(), font(26, True), 290, (255, 212, 92)),
                            (name, font(64, True), 330, (255, 255, 255))]:
        d.text(((W - d.textlength(text, font=f)) // 2, y), text, font=f, fill=col)
    for i, line in enumerate(wrap(d, blurb, font(26), 900)):
        d.text(((W - d.textlength(line, font=font(26))) // 2, 425 + i * 36), line, font=font(26), fill=(201, 209, 227))
    shot = Image.open(SHOTS / f"{slug}-desk.png").convert("RGB").crop((0, 34, 1366, 1400))
    shot.thumbnail((W - 160, 1000))
    x = (W - shot.width) // 2
    pg.paste(shot, (x, 580))
    d.rectangle((x, 580, x + shot.width, 580 + shot.height), outline=(231, 233, 238), width=2)
    d.text((80, H - 95), "View it live: " + URL + slug + "/", font=font(22, True), fill=NAVY)
    d.text((80, H - 60), "Thiru Janarthana Matriculation Higher Secondary School · tjmhss.in · Prepared by MI Media Labs. Preview only.",
           font=font(18), fill=MUTED)
    return pg


def save(pages, out):
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150, quality=82)
    print(out.name, len(pages), "pages", out.stat().st_size // 1024, "KB")


def main():
    """python tools/make_pdf.py        -> the two new options
       python tools/make_pdf.py old    -> the first three
       python tools/make_pdf.py refs   -> one per reference site (6 to 10)"""
    import sys
    old, refs = "old" in sys.argv, "refs" in sys.argv
    opts, first = (OPTS, 1) if old else (REFS, 6) if refs else (NEW, 4)
    pages = [cover(opts, f"New home page: {len(opts)} {'' if old else 'new '}design options")]
    for i, (slug, n, name, blurb) in enumerate(opts, first):
        body = desktop_pages(slug, n, name) + mobile_page(slug, n, name)
        pages += body
        save([option_cover(slug, n, name, blurb)] + body,
             ROOT / f"TJMHSS-home-option-{i}-{name.replace(' ', '-')}.pdf")
    save(pages, ROOT / ("TJMHSS-home-page-options.pdf" if old else "TJMHSS-reference-inspired-home-pages.pdf" if refs else "TJMHSS-new-home-page-options.pdf"))


if __name__ == "__main__":
    main()
