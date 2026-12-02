"""Compose 1920x1080 training frames from script.json: a colored band with kicker, title and caption, the screenshot below with gold callout boxes.

Usage: python make_frames.py script.json --out frames [--logo logo.png] [--band 34495E] [--accent E0A100]
Each slide may carry: kicker, title, caption, shot (image path), crop [x0,y0,x1,y1], boxes [[x0,y0,x1,y1], ...] in shot pixels.
A slide with no shot becomes a title card (title and caption centered). Writes f00.png, f01.png, ... in slide order.
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(bold, size):
    for name in (("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf")):
        for d in (r"C:\Windows\Fonts", "/Library/Fonts", "/usr/share/fonts/truetype/dejavu"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(d, text, f, width):
    out, line = [], ""
    for w in (text or "").split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=f) > width and line:
            out.append(line); line = w
        else:
            line = t
    return out + ([line] if line else [])


def frame(s, base, band, accent, logo):
    im = Image.new("RGB", (W, H), band); d = ImageDraw.Draw(im)
    soft = (205, 220, 224)
    if logo:
        lg = Image.open(logo).convert("RGBA"); lg = lg.resize((int(lg.width * 46 / lg.height), 46), Image.LANCZOS)
        im.paste(lg, (W - lg.width - 60, 40), lg)
    if not s.get("shot"):   # title or end card
        y = 380
        for ln in wrap(d, s.get("title", ""), font(True, 80), W - 300):
            d.text((W // 2, y), ln, font=font(True, 80), fill="white", anchor="mm"); y += 96
        for ln in wrap(d, s.get("caption", ""), font(False, 38), W - 400):
            y += 10; d.text((W // 2, y + 30), ln, font=font(False, 38), fill=soft, anchor="mm"); y += 50
        return im
    d.text((60, 34), (s.get("kicker") or "").upper(), font=font(True, 28), fill=accent)
    d.text((60, 70), s.get("title", ""), font=font(True, 54), fill="white")
    y = 150
    for ln in wrap(d, s.get("caption", ""), font(False, 32), W - 120)[:2]:
        d.text((60, y), ln, font=font(False, 32), fill=soft); y += 44
    shot = Image.open(os.path.join(base, s["shot"])).convert("RGB")
    c = s.get("crop") or [0, 0, shot.width, shot.height]
    shot = shot.crop(c); sd = ImageDraw.Draw(shot)
    for b in s.get("boxes", []):
        sd.rounded_rectangle((b[0] - 8 - c[0], b[1] - 8 - c[1], b[2] + 8 - c[0], b[3] + 8 - c[1]), radius=8, outline=accent, width=4)
    top, room_w, room_h = y + 20, W - 120, H - y - 60
    k = min(room_w / shot.width, room_h / shot.height)
    shot = shot.resize((int(shot.width * k), int(shot.height * k)), Image.LANCZOS)
    x = (W - shot.width) // 2
    d.rectangle((x - 4, top - 4, x + shot.width + 3, top + shot.height + 3), fill=(255, 255, 255))
    im.paste(shot, (x, top))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("--out", required=True); ap.add_argument("--logo")
    ap.add_argument("--band", default="34495E"); ap.add_argument("--accent", default="E0A100")
    a = ap.parse_args()
    cfg = json.load(open(a.script, encoding="utf-8")); base = os.path.dirname(os.path.abspath(a.script))
    os.makedirs(a.out, exist_ok=True)
    for i, s in enumerate(cfg["slides"]):
        p = os.path.join(a.out, f"f{i:02}.png")
        frame(s, base, rgb(a.band), rgb(a.accent), a.logo).save(p)
        print(p)


if __name__ == "__main__":
    main()
