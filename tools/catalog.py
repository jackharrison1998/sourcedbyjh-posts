"""Sourced By JH catalog PDF for WhatsApp (VIP community or one client).

Usage:
  python3 catalog.py items.json out.pdf --title "Moncler Collection" [--client "John"] [--no-prices]

items.json: list of {brand, title, sellingPrice (optional), image (URL or path), size (optional), condition (optional)}.
Pages are 1080x1350 (phone friendly). Cover, then 4 numbered pieces a page, then a how-to-order page.
"""
import argparse, datetime, io, json, os, re, textwrap, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H = 1080, 1350
F = os.environ.get("FONT_DIR", "/usr/share/fonts/opentype/inter/")
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.environ.get("SBJH_LOGO", os.path.join(HERE, "..", "brand", "logo.png"))
INK, GREY, LIGHT = (17, 17, 17), (110, 110, 110), (232, 232, 232)

def font(n, s): return ImageFont.truetype(F + n, s)

BRANDS = {"hermes": "HERMÈS", "hermès": "HERMÈS", "patek philippe": "PATEK PHILIPPE"}

def spaced(d, cx, y, s, f, sp, fill):
    w = sum(d.textlength(c, font=f) for c in s) + sp * (len(s) - 1)
    x = cx - w / 2
    for c in s:
        d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp

def clean_title(brand, t):
    t = re.sub(r"[•·]+", " ", t or "").strip()
    t = re.sub(r"\s+", " ", t)
    if t.isupper(): t = t.title()
    for b in [brand, "Hermes", "Hermès"]:
        if b and t.lower().startswith(b.lower() + " "): t = t[len(b) + 1:]
    return t.strip(" -")

def load(src):
    try:
        if str(src).startswith("http"):
            with urllib.request.urlopen(src, timeout=60) as r: src = io.BytesIO(r.read())
        im = Image.open(src); im.load()
    except Exception:
        return None
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert("RGB")
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 18 else 0)
    box = diff.getbbox()
    if box:
        pad = int(max(im.size) * 0.02)
        im = im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))
    return im

def fit(im, bw, bh):
    s = min(bw / im.width, bh / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

def logo(size):
    return Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)

def cover(title, client, count):
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    L = 300; lg = logo(L); img.paste(lg, ((W - L) // 2, 260), lg)
    spaced(d, W / 2, 640, title.upper(), font("Inter-SemiBold.otf", 46), 8, INK)
    y = 718
    if client:
        d.text((W / 2, y), f"Prepared for {client}", font=font("Inter-Regular.otf", 34), fill=GREY, anchor="ma"); y += 56
    d.text((W / 2, y), datetime.date.today().strftime("%-d %B %Y") + f"  ·  {count} pieces", font=font("Inter-Regular.otf", 30), fill=GREY, anchor="ma")
    d.line([(W / 2 - 50, 880), (W / 2 + 50, 880)], fill=LIGHT, width=2)
    spaced(d, W / 2, 1180, "SOURCED BY JH", font("Inter-Medium.otf", 22), 6, GREY)
    d.text((W / 2, 1220), "Luxury sourcing & personal shopping", font=font("Inter-Regular.otf", 24), fill=GREY, anchor="ma")
    return img

def grid_page(items, start, prices):
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    M, G = 40, 20
    cw, ch = (W - 2 * M - G) // 2, (H - 2 * M - G - 60) // 2
    for k, it in enumerate(items):
        x = M + (k % 2) * (cw + G); y = M + (k // 2) * (ch + G)
        d.rectangle([x, y, x + cw, y + ch], outline=LIGHT, width=2)
        im = it.get("_img")
        ih = ch - 210
        if im:
            p = fit(im, cw - 60, ih - 40); img.paste(p, (x + (cw - p.width) // 2, y + 20 + (ih - 40 - p.height) // 2))
        d.text((x + 22, y + 18), f"{start + k:02d}", font=font("Inter-SemiBold.otf", 26), fill=GREY)
        ty = y + ih
        brand = BRANDS.get(it["brand"].lower(), it["brand"].upper())
        spaced(d, x + cw / 2, ty, brand, font("Inter-SemiBold.otf", 22), 4, INK)
        lines = textwrap.wrap(clean_title(it["brand"], it["title"]), 30)[:2]
        for i, ln in enumerate(lines):
            d.text((x + cw / 2, ty + 40 + 36 * i), ln, font=font("Inter-Regular.otf", 27), fill=(60, 60, 60), anchor="ma")
        extra = " · ".join(v for v in [it.get("size"), it.get("condition")] if v)
        if extra:
            d.text((x + cw / 2, ty + 116), extra, font=font("Inter-Regular.otf", 22), fill=GREY, anchor="ma")
        price = "£{:,.0f}".format(it["sellingPrice"]) if prices and it.get("sellingPrice") else "Price on request"
        d.text((x + cw / 2, ty + 150), price, font=font("Inter-Bold.otf", 34 if prices and it.get("sellingPrice") else 26), fill=INK, anchor="ma")
    d.text((W / 2, H - 62), "Reply with the number to secure a piece", font=font("Inter-Medium.otf", 24), fill=GREY, anchor="ma")
    return img

def back_page():
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    spaced(d, W / 2, 300, "HOW TO ORDER", font("Inter-SemiBold.otf", 40), 8, INK)
    steps = ["Reply with the number of the piece you want",
             "I confirm size, condition and delivery time",
             "Pay securely and I ship it to your door",
             "Can't see what you're after? Tell me and I'll source it"]
    y = 420
    for i, s in enumerate(steps, 1):
        d.text((W / 2, y), f"{i}", font=font("Inter-Bold.otf", 34), fill=INK, anchor="ma")
        d.text((W / 2, y + 50), s, font=font("Inter-Regular.otf", 30), fill=(60, 60, 60), anchor="ma")
        y += 140
    L = 170; lg = logo(L); img.paste(lg, ((W - L) // 2, 1020), lg)
    return img

def build(items, out, title, client=None, prices=True):
    for it in items: it["_img"] = load(it["image"])
    items = [it for it in items if it["_img"] is not None]
    pages = [cover(title, client, len(items))]
    for i in range(0, len(items), 4):
        pages.append(grid_page(items[i:i + 4], i + 1, prices))
    pages.append(back_page())
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=150)
    return pages, items

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("items"); ap.add_argument("out")
    ap.add_argument("--title", default="New In"); ap.add_argument("--client")
    ap.add_argument("--no-prices", action="store_true")
    a = ap.parse_args()
    pages, kept = build(json.load(open(a.items)), a.out, a.title, a.client, not a.no_prices)
    print(f"{a.out}: {len(pages)} pages, {len(kept)} pieces")
