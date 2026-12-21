"""Sourced By JH story images (1080x1920) for Snapchat and Instagram stories.

Usage:
  python3 tools/story_images.py items.json out_dir

items.json is a list of objects with: brand, title, sku (optional), sellingPrice, image (URL or local path).
Selling price must already include the fee (supplier price + 20%, rounded up to £5, or £10 above £1,000).
Needs: pip install pillow; Inter fonts (set FONT_DIR if not in /usr/share/fonts/opentype/inter/).
Layout: product on white, brand, name (max 2 lines), price, black DM TO ORDER button, logo centred
near the bottom. Nothing sits in the top or bottom 250px, where Snapchat and Instagram put their buttons.
"""
import json, os, re, sys, textwrap, urllib.request, io
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "brand", "logo.png")

W, H = 1080, 1920
F = os.environ.get("FONT_DIR", "/usr/share/fonts/opentype/inter/")
def font(name, size): return ImageFont.truetype(F + name, size)

BRANDS = {"rolex": "ROLEX", "patek philippe": "PATEK PHILIPPE", "hermes": "HERMÈS", "hermès": "HERMÈS",
          "chanel": "CHANEL", "louis vuitton": "LOUIS VUITTON", "chrome hearts": "CHROME HEARTS",
          "canada goose": "CANADA GOOSE", "supreme": "SUPREME"}

def clean_title(brand, title, sku):
    t = title.strip()
    for b in [brand, "Hermes", "Hermès", "Louis Vuitton", "Chanel", "Chrome Hearts", "Canada Goose", "Supreme"]:
        if t.lower().startswith(b.lower() + " "):
            t = t[len(b) + 1:]
    if brand.lower() in ("rolex", "patek philippe") and sku:
        t = f"{t}  ·  Ref. {sku}"
    return t

def load_product(path):
    if str(path).startswith("http"):
        with urllib.request.urlopen(path, timeout=60) as r:
            path = io.BytesIO(r.read())
    im = Image.open(path)
    im.load()
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    im = im.convert("RGB")
    # trim near-white margins
    diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255)))
    diff = diff.convert("L").point(lambda v: 255 if v > 18 else 0)
    box = diff.getbbox()
    if box:
        pad = int(max(im.size) * 0.02)
        box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
        im = im.crop(box)
    return im

def text_w(d, s, f, spacing=0):
    return d.textlength(s, font=f) + spacing * max(0, len(s) - 1)

def draw_spaced(d, xy_center_y, s, f, spacing, fill):
    cx, y = xy_center_y
    x = cx - text_w(d, s, f, spacing) / 2
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + spacing

def money(v): return "£{:,.0f}".format(v)

def make(item, src, out):
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    brand = BRANDS.get(item["brand"].lower(), item["brand"].upper())
    title = clean_title(item["brand"], item["title"], item.get("sku"))
    lines = textwrap.wrap(title, 34)[:2]
    # layout built from the bottom up so the button and logo never move
    L = 112
    logo_top = 1660 - L
    btn_h, btn_w = 78, 360
    btn_top = logo_top - 56 - btn_h
    price_top = btn_top - 36 - 72
    rule_y = price_top - 34
    title_top = rule_y - 26 - 52 * len(lines)
    brand_top = title_top - 60

    # product, same box every time (fits the two-line case)
    p = load_product(src)
    top, box_w = 270, 900
    box_h = (1660 - L - 56 - btn_h - 36 - 72 - 34 - 26 - 104 - 60 - 50) - top
    s_ = min(box_w / p.width, box_h / p.height)
    p = p.resize((max(1, int(p.width * s_)), max(1, int(p.height * s_))), Image.LANCZOS)
    img.paste(p, ((W - p.width) // 2, top + (box_h - p.height) // 2))

    draw_spaced(d, (W / 2, brand_top), brand, font("Inter-SemiBold.otf", 34), 6, (17, 17, 17))
    tf = font("Inter-Regular.otf", 38)
    for i, ln in enumerate(lines):
        d.text((W / 2, title_top + 52 * i), ln, font=tf, fill=(60, 60, 60), anchor="ma")
    d.line([(W / 2 - 40, rule_y), (W / 2 + 40, rule_y)], fill=(205, 205, 205), width=2)
    d.text((W / 2, price_top), money(item["sellingPrice"]), font=font("Inter-Bold.otf", 72), fill=(0, 0, 0), anchor="ma")

    bf = font("Inter-SemiBold.otf", 26)
    bx = (W - btn_w) // 2
    d.rectangle([bx, btn_top, bx + btn_w, btn_top + btn_h], fill=(0, 0, 0))
    draw_spaced(d, (W / 2, btn_top + (btn_h - 26) / 2 - 4), "DM TO ORDER", bf, 5, (255, 255, 255))

    logo = Image.open(LOGO).convert("RGBA").resize((L, L), Image.LANCZOS)
    img.paste(logo, ((W - L) // 2, logo_top), logo)
    img.save(out, quality=92)

if __name__ == "__main__":
    items = json.load(open(sys.argv[1]))
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    for i, it in enumerate(items):
        slug = re.sub(r"[^A-Za-z0-9]+", "-", it["brand"] + " " + it["title"]).strip("-")[:60]
        out = os.path.join(out_dir, f"{i+1:02d} {slug}.jpg")
        make(it, it["image"], out)
        print(out)
