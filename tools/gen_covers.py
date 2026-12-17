#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WhaleVC 内置音色封面生成器（程序化、无外部素材、无版权风险）"""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

S = 1024          # final size
SS = 2            # supersample
W = S * SS
def _find(cands, fallback=None):
    for c in cands:
        if Path(c).exists():
            return c
    if fallback:
        return fallback
    raise SystemExit("找不到可用字体，请用 --font-cjk / --font-latin 指定字体文件")

CJK = _find([
    "/system/fonts/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
])
LATIN = _find([
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/system/fonts/Roboto-Regular.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
], fallback=CJK)

VOICES = {
    "yinlai_female_gentle": dict(name="温柔女声", sub="YINLAI · GENTLE FEMALE", sr="40 kHz", idx=1, f0=272.0,
        a=(64, 224, 208), b=(214, 244, 255), bg=(8, 18, 26)),
    "yinlai_female_bright": dict(name="清亮女声", sub="YINLAI · BRIGHT FEMALE", sr="40 kHz", idx=2, f0=250.3,
        a=(64, 196, 255), b=(255, 214, 120), bg=(7, 15, 28)),
    "yinlai_male_deep": dict(name="沉稳男声", sub="YINLAI · DEEP MALE", sr="40 kHz", idx=3, f0=176.0,
        a=(92, 112, 255), b=(255, 170, 96), bg=(9, 11, 24)),
    "yinlai_male_young": dict(name="青年男声", sub="YINLAI · YOUNG MALE", sr="40 kHz", idx=4, f0=203.7,
        a=(72, 170, 255), b=(150, 255, 190), bg=(7, 16, 22)),
    "maobailing": dict(name="猫白灵", sub="MAOBAILING · SPIRITED FEMALE", sr="40 kHz", idx=5, f0=None,
        a=(190, 120, 255), b=(255, 150, 210), bg=(16, 10, 28)),
    "rio": dict(name="Rio 男声中音", sub="RIO · MEDIUM MALE", sr="48 kHz", idx=6, f0=None,
        a=(120, 160, 230), b=(240, 170, 120), bg=(9, 14, 22)),
    "vctk_p340_young_female": dict(name="少女·清甜", sub="VCTK P340 · YOUNG FEMALE", sr="40 kHz", idx=7, f0=211.1,
        a=(90, 230, 190), b=(255, 200, 160), bg=(8, 20, 20)),
    "vctk_p323_young_female": dict(name="少女·明亮", sub="VCTK P323 · YOUNG FEMALE", sr="40 kHz", idx=8, f0=219.8,
        a=(90, 190, 255), b=(255, 150, 140), bg=(8, 16, 28)),
    "vctk_p280_mature_female": dict(name="知性女声", sub="VCTK P280 · MATURE FEMALE", sr="40 kHz", idx=9, f0=181.9,
        a=(210, 120, 200), b=(255, 200, 150), bg=(18, 11, 24)),
    "vctk_p226_male": dict(name="青年男声·清朗", sub="VCTK P226 · YOUNG MALE", sr="40 kHz", idx=10, f0=113.5,
        a=(110, 180, 240), b=(240, 220, 170), bg=(8, 14, 24)),
    "vctk_p274_male": dict(name="青年男声·沉稳", sub="VCTK P274 · YOUNG MALE", sr="40 kHz", idx=11, f0=103.7,
        a=(70, 190, 200), b=(220, 150, 110), bg=(8, 18, 20)),
}

def lerp(c1, c2, t):
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))

def radial_bg(bg):
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    cx, cy = W * 0.52, W * 0.40
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (W * 0.72)
    d = np.clip(d, 0, 1)
    center = np.array([bg[0] + 18, bg[1] + 24, bg[2] + 34], dtype=np.float32)
    edge = np.array(bg, dtype=np.float32)
    arr = center[None, None, :] * (1 - d[..., None]) + edge[None, None, :] * d[..., None]
    return arr

def add_aurora(arr, color, cx, cy, rx, ry, strength=0.55):
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    c = np.array(color, dtype=np.float32)
    arr += g[..., None] * c[None, None, :] * strength
    return arr

def draw_orb(img, seed, f0, ca, cb, bg):
    rng = random.Random(seed)
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = W * 0.50, W * 0.425
    R = W * 0.245
    freq = 0.020 if not f0 else 0.018 + 0.006 * (f0 / 200.0)
    n_lines = 96
    for i in range(n_lines):
        v = (i / (n_lines - 1)) * 2 - 1          # -1..1
        y0 = cy + v * R * 0.98
        half = math.sqrt(max(0.0, 1 - v * v)) * R
        if half < 4:
            continue
        amp = (0.10 + 0.34 * (1 - abs(v))) * R * (0.75 + 0.25 * math.sin(seed + i * 0.7))
        phase = seed * 0.13 + i * 0.21
        pts = []
        steps = 220
        for k in range(steps + 1):
            t = k / steps * 2 - 1            # -1..1
            x = cx + t * half
            env = math.sqrt(max(0.0, 1 - t * t)) * math.sqrt(max(0.0, 1 - v * v))
            wave = math.sin(freq * (x - cx) + phase) * 0.62 + math.sin(freq * 2.37 * (x - cx) + phase * 1.7) * 0.38
            y = y0 + amp * env * wave
            pts.append((x, y))
        # color gradient left->right
        for k in range(steps):
            t = k / steps
            col = lerp(ca, cb, 0.5 + 0.5 * math.sin((t - 0.5) * math.pi * 1.2 + seed))
            alpha = int(70 + 110 * (1 - abs(v)) ** 0.7)
            d.line([pts[k], pts[k + 1]], fill=col + (alpha,), width=2)
    # clip to circle
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx - R * 1.06, cy - R * 1.06, cx + R * 1.06, cy + R * 1.06], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(W * 0.012))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    # glow
    glow = layer.filter(ImageFilter.GaussianBlur(W * 0.018))
    img.alpha_composite(glow)
    img.alpha_composite(layer)
    # orbit ring
    ring = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rw, rh = R * 1.42, R * 0.42
    box = [cx - rw, cy - rh, cx + rw, cy + rh]
    rd.ellipse(box, outline=ca + (120,), width=3)
    ring = ring.rotate(-18, center=(cx, cy), resample=Image.BICUBIC)
    img.alpha_composite(ring.filter(ImageFilter.GaussianBlur(W * 0.004)))
    img.alpha_composite(ring)
    # particles
    p = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    pd = ImageDraw.Draw(p)
    for _ in range(70):
        ang = rng.random() * math.tau
        rad = R * (1.15 + rng.random() * 0.85)
        x = cx + math.cos(ang) * rad
        y = cy + math.sin(ang) * rad * 0.75
        if not (0 < x < W and 0 < y < W):
            continue
        r = rng.choice([1, 1, 1, 2, 2, 3])
        col = lerp(ca, cb, rng.random())
        pd.ellipse([x - r, y - r, x + r, y + r], fill=col + (rng.randint(60, 170),))
    img.alpha_composite(p)

def spaced_text(draw, xy, text, font, fill, spacing=2.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + spacing

def label(img, name, sub, sr, idx, ca, cb):
    # bottom scrim
    scrim = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(int(W * 0.62), W):
        t = (y - W * 0.62) / (W * 0.38)
        sd.line([(0, y), (W, y)], fill=(4, 6, 12, int(235 * max(0.0, t) ** 1.5)))
    img.alpha_composite(scrim)
    d = ImageDraw.Draw(img)
    f_small = ImageFont.truetype(LATIN, int(W * 0.0135))
    f_name = ImageFont.truetype(CJK, int(W * 0.047), index=2)
    f_sub = ImageFont.truetype(LATIN, int(W * 0.0145))
    f_micro = ImageFont.truetype(LATIN, int(W * 0.0115))
    left = W * 0.075
    base_y = W * 0.785
    # top micro
    spaced_text(d, (left, W * 0.072), "WHALEVC  /  BUILT-IN VOICE", f_micro, (220, 230, 240, 150), spacing=2.2)
    top_right = f"RVC v2  ·  {sr}"
    tw = d.textlength(top_right, font=f_micro)
    d.text((W - left - tw, W * 0.072), top_right, font=f_micro, fill=(220, 230, 240, 150))
    # accent line
    d.line([(left, base_y - W * 0.025), (left + W * 0.085, base_y - W * 0.025)], fill=ca + (255,), width=max(2, int(W * 0.0022)))
    # name
    d.text((left, base_y - W * 0.012), name, font=f_name, fill=(255, 255, 255, 245))
    # sub
    spaced_text(d, (left, base_y + W * 0.062), sub, f_sub, lerp(ca, cb, 0.35) + (235,), spacing=1.6)
    # index
    d.text((left, base_y + W * 0.105), f"VOICE {idx:02d} / 11", font=f_micro, fill=(200, 210, 225, 140))
    # tiny wave mark right
    wx, wy = W - left - W * 0.12, base_y + W * 0.085
    pts = []
    for k in range(40):
        t = k / 39
        pts.append((wx + t * W * 0.12, wy + math.sin(t * math.tau * 3 + idx) * W * 0.012 * (1 - abs(t * 2 - 1))))
    d.line(pts, fill=cb + (180,), width=max(2, int(W * 0.0018)))

def make(vid, cfg, out):
    seed = cfg["idx"] * 17 + 3
    arr = radial_bg(cfg["bg"])
    arr = add_aurora(arr, cfg["a"], W * 0.32, W * 0.30, W * 0.42, W * 0.36, 0.42)
    arr = add_aurora(arr, cfg["b"], W * 0.72, W * 0.48, W * 0.40, W * 0.38, 0.28)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")
    draw_orb(img, seed, cfg["f0"], cfg["a"], cfg["b"], cfg["bg"])
    label(img, cfg["name"], cfg["sub"], cfg["sr"], cfg["idx"], cfg["a"], cfg["b"])
    # grain
    rng = np.random.default_rng(seed)
    arr = np.array(img.convert("RGB"), dtype=np.int16)
    arr += rng.normal(0, 2.2, arr.shape).astype(np.int16)
    # vignette
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    d = np.sqrt((xx - W/2)**2 + (yy - W/2)**2) / (W * 0.75)
    vig = np.clip(1.0 - 0.42 * np.clip(d, 0, 1)**2.2, 0, 1)
    arr = (arr * vig[..., None]).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").resize((S, S), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=90, method=6)
    return out

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--font-cjk" in args:
        CJK = args[args.index("--font-cjk") + 1]
    if "--font-latin" in args:
        LATIN = args[args.index("--font-latin") + 1]
    outdir = Path(args[0] if args and not args[0].startswith("--") else "covers")
    for vid, cfg in VOICES.items():
        p = make(vid, cfg, outdir / f"{vid}.webp")
        print(vid, p.stat().st_size, flush=True)
