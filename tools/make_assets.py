"""Draws the share image and the icon set. Run when the design changes:  python tools/make_assets.py

Uses the site's own fonts (fonts/*.woff2) and the portrait characters in data/site.json.
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER, GRID, BLUE, INK, MUTED = (251, 252, 254), (230, 237, 249), (29, 68, 181), (15, 26, 58), (86, 102, 138)


def p(*parts):
    return os.path.join(ROOT, *parts)


def archivo(size, weight=900, width=62):
    f = ImageFont.truetype(p("fonts", "archivo-latin.woff2"), size)
    f.set_variation_by_axes([weight, width])          # axes order: weight, width
    return f


def newsreader(size, weight=500):
    f = ImageFont.truetype(p("fonts", "newsreader-latin.woff2"), size)
    f.set_variation_by_axes([weight, 24])             # axes order: weight, optical size
    return f


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def fit_font(text, max_width, start=200):
    size = start
    while size > 20 and archivo(size).getlength(text) > max_width:
        size -= 4
    return archivo(size)


def mono_font(size=12):
    # Hinglish: Windows/Linux/macOS ke liye cross-platform monospace font fallback list
    candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "DejaVuSansMono.ttf",
    ]
    for font_path in candidates:
        try:
            return ImageFont.truetype(font_path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_og(rows, ramp, out):
    """1200 by 630: name, tagline and the portrait drawn in characters."""
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 32):
        d.line([(x, 0), (x, H)], fill=GRID)
    for y in range(0, H, 32):
        d.line([(0, y), (W, y)], fill=GRID)
    left, colw = 64, 640
    name = fit_font("Chandransh", colw)
    d.text((left, 64), "Chandransh", font=name, fill=INK)
    d.text((left, 64 + name.size * 0.86), "Gupta", font=name, fill=INK)
    ry = 64 + int(name.size * 1.86) + 18                       # a ruler under the name
    d.line([(left, ry), (left + colw, ry)], fill=BLUE, width=3)
    for i, x in enumerate(range(left, left + colw + 1, 8)):
        tall = 22 if i % 10 == 0 else 13 if i % 5 == 0 else 7
        d.line([(x, ry), (x, ry - tall)], fill=BLUE, width=2 if i % 10 == 0 else 1)
    d.text((left, ry + 30), "Systems that are honest", font=newsreader(44), fill=INK)
    d.text((left, ry + 82), "about what they know.", font=newsreader(44), fill=INK)
    d.text((left, ry + 156), "AI and cybersecurity engineer", font=archivo(30, 700, 90), fill=MUTED)
    d.text((left, H - 70), "chandranshgupta.github.io", font=archivo(28, 800, 85), fill=BLUE)
    mono = mono_font(12)                                        # Hinglish: portrait ke liye cross-platform monospace font
    cw, ch = 6.0, 11.0
    px0, py0 = W - 64 - int(cw * len(rows[0])), 90
    for r, line in enumerate(rows):
        for c, k in enumerate(line):
            if k == " ":
                continue
            dens = ramp.index(k)
            col = INK if dens >= 10 else mix(PAPER, BLUE, 0.35 + 0.65 * dens / (len(ramp) - 1))
            d.text((px0 + c * cw, py0 + r * ch), k, font=mono, fill=col)
    im.save(out, quality=88, optimize=True)


def monogram(size):
    """The 'CG' tile: white letters on the site's blue."""
    im = Image.new("RGB", (size, size), BLUE)
    d = ImageDraw.Draw(im)
    font = archivo(int(size * 0.62), 900, 70)
    box = d.textbbox((0, 0), "CG", font=font)
    d.text(((size - (box[2] - box[0])) / 2 - box[0], (size - (box[3] - box[1])) / 2 - box[1]), "CG", font=font, fill=(255, 255, 255))
    return im


def make_icons(out_dir):
    monogram(180).save(os.path.join(out_dir, "apple-touch-icon.png"), optimize=True)
    monogram(192).save(os.path.join(out_dir, "icon-192.png"), optimize=True)
    monogram(512).save(os.path.join(out_dir, "icon-512.png"), optimize=True)
    monogram(256).save(os.path.join(out_dir, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])


def main():
    with open(p("data", "site.json"), encoding="utf8") as f:
        art = json.load(f)["art"]
    make_og(art["rows"], art["ramp"], p("og-cover.jpg"))
    make_icons(ROOT)


if __name__ == "__main__":
    main()
