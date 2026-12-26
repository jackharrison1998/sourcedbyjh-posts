"""Sourced By JH 'New this week' feed drops (1080x1440), the Dec 2026 vibrant style.

Usage: python3 tools/drop_posts.py drops.json out_dir/
drops.json: list of {
  "image": URL or path of the supplier photo,
  "eyebrow": "NEW THIS WEEK · WATCHES",
  "headline": "Ice blue\\nDaytona.",           (max 2 short lines)
  "detail": "Rolex Daytona 116506 · Platinum",
  "accent": "#9FDCEB",                          (colour picked from the piece)
  "mode": "cover" | "frame",                    (optional; default: cover for portrait photos, frame for square/landscape)
  "focus_y": 0.33,                              (optional, cover mode: 0 top .. 1 bottom crop bias)
  "name": "daytona"                             (output file name)
}
cover = full-bleed photo with dark gradient and white text. frame = colour-blocked editorial card (no blur, no AI).
Needs: pip install pillow. Fonts in brand/fonts.
"""
import json, os, sys, io, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(ROOT, "brand", "fonts")
LOGO = os.path.join(ROOT, "brand", "logo-512.png")
W, H, M = 1080, 1440, 64
def F(n, s): return ImageFont.truetype(os.path.join(FD, n), s)
def load(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        return Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read())).convert("RGB")
    return Image.open(src).convert("RGB")
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def logo(size):
    lg = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size-1, size-1), fill=255)
    lg.putalpha(Image.composite(lg.getchannel("A"), m, m)); return lg
def cover(im, fy):
    w, h = im.size; s = max(W/w, H/h); im = im.resize((round(w*s), round(h*s)), Image.LANCZOS)
    x = (im.width-W)//2; y = int((im.height-H)*fy); return im.crop((x, y, x+W, y+H))
def gradient():
    g = Image.new("L", (1, H))
    for y in range(H):
        t = y/H
        a = 0.45*(1-t/0.18) if t < 0.18 else (0 if t < 0.48 else min(0.95, 0.82*(t-0.48)/0.30 if t < 0.78 else 0.82+0.13*(t-0.78)/0.22))
        g.putpixel((0, y), int(255*max(0, a)))
    return g.resize((W, H))
def eyebrow(d, xy, text, accent, fill, f):
    x, y = xy; d.ellipse((x, y+6, x+16, y+22), fill=accent); x += 34
    for ch in text: d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + 6
def tag(d, x, y, text, bg, fg, f):
    tw = sum(d.textlength(c, font=f)+3.6 for c in text); d.rounded_rectangle((x, y, x+tw+44, y+52), 6, fill=bg)
    cx = x+22
    for c in text: d.text((cx, y+12), c, font=f, fill=fg); cx += d.textlength(c, font=f)+3.6
def make(it, out):
    im = load(it["image"]); acc = hexrgb(it["accent"])
    mode = it.get("mode") or ("cover" if im.height/im.width > 1.15 else "frame")
    lines = it["headline"].split("\n")
    if mode == "cover":
        bg = cover(im, it.get("focus_y", 0.33)).convert("RGBA")
        bg.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)]*3, gradient())))
        d = ImageDraw.Draw(bg); white = (255, 255, 255)
        eyebrow(d, (M, 64), it["eyebrow"], acc, white, F("Inter-SemiBold.otf", 28))
        hf = F("Inter-ExtraBold.otf", 104); top = H-250-len(lines)*104
        tag(d, M, top-70, "PRICE ON REQUEST", acc, (11, 11, 11), F("Inter-Bold.otf", 26))
        for i, ln in enumerate(lines): d.text((M, top+i*104), ln, font=hf, fill=white)
        d.text((M, H-210), it["detail"], font=F("Inter-Medium.otf", 32), fill=(225, 225, 225))
        d.line((M, H-120, W-M, H-120), fill=(90, 90, 90), width=2)
        bf = F("Inter-SemiBold.otf", 28); d.text((M, H-92), "@sourcedbyjh", font=bf, fill=white)
        cta = "DM or tap the link in bio →"; d.text((W-M-d.textlength(cta, font=bf), H-92), cta, font=bf, fill=acc)
        bg.alpha_composite(logo(96), (W-60-96, 48))
    else:
        bg = Image.new("RGBA", (W, H), acc+(255,)); d = ImageDraw.Draw(bg); ink = tuple(int(c*0.12) for c in acc)
        eyebrow(d, (M, 70), it["eyebrow"], ink, ink, F("Inter-Bold.otf", 28))
        bg.alpha_composite(logo(96), (W-60-96, 46))
        hf = F("Inter-ExtraBold.otf", 100)
        for i, ln in enumerate(lines): d.text((M, 175+i*100), ln, font=hf, fill=ink)
        py = 175+len(lines)*100+40; ph = H-py-200; pw = W-2*M
        w, h = im.size; s = max(pw/w, ph/h); p = im.resize((round(w*s), round(h*s)), Image.LANCZOS)
        p = p.crop(((p.width-pw)//2, (p.height-ph)//2, (p.width-pw)//2+pw, (p.height-ph)//2+ph))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((M, py+24, M+pw, py+ph+24), 18, fill=ink+(90,))
        bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
        m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw-1, ph-1), 18, fill=255)
        bg.paste(p, (M, py), m)
        d.text((M, H-170), it["detail"], font=F("Inter-SemiBold.otf", 32), fill=ink)
        tag(d, M, H-110, "PRICE ON REQUEST", ink, acc, F("Inter-Bold.otf", 26))
    bg.convert("RGB").save(out, quality=92)
if __name__ == "__main__":
    items = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    for i, it in enumerate(items):
        out = os.path.join(od, f"{i+1:02d}_{it.get('name', 'drop')}.jpg"); make(it, out); print(out)
