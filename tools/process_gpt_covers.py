#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
process_gpt_covers.py — 把 GPT 生成的 3D 琉璃封面（带白色圆角边）处理成 App 可用的 1024×1024 WebP

功能：
  1. 自动检测并裁掉白色圆角边（near-white 背景 + 圆角）；
  2. 对四个圆角里残留的白色像素做最近邻内容填充，避免白角；
  3. 居中裁成正方形并缩放到 1024×1024；
  4. 保存为 WebP（quality 90，>500KB 自动降 quality 85/80）；
  5. 校验：1024×1024、WebP、<500KB、外圈无大面积白色。

用法：
  python3 process_gpt_covers.py --inbox . --out ../covers_gpt_processed
  python3 process_gpt_covers.py --inbox . --out ../covers_gpt_processed --dry-run

文件名映射：
  * 优先用文件名（不含扩展名）直接匹配 11 个 id，例如 `rio.png`；
  * 其次支持 01..11 / 1..11（按 catalog 顺序）；
  * 也可以用 --map mapping.json 指定 {"01.png": "rio", ...}。
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ORDER = [
    "yinlai_female_gentle", "yinlai_female_bright", "yinlai_male_deep", "yinlai_male_young",
    "maobailing", "rio",
    "vctk_p340_young_female", "vctk_p323_young_female", "vctk_p280_mature_female",
    "vctk_p226_male", "vctk_p274_male",
]
EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}

def near_white(arr):
    # RGB 三通道都 >= 240 视为白底；对灰白也有效
    return arr.min(axis=-1) >= 240

def fill_border_white(arr):
    """只填充与图像边界连通的白色区域（白边/白圆角），保留画面内部的白色高光。"""
    arr = arr.astype(np.uint8)
    white = near_white(arr)
    if not white.any():
        return arr
    labels, n = ndimage.label(white)
    if n == 0:
        return arr
    border_labels = set(np.unique(labels[0, :]).tolist()) | set(np.unique(labels[-1, :]).tolist()) \
        | set(np.unique(labels[:, 0]).tolist()) | set(np.unique(labels[:, -1]).tolist())
    border_labels.discard(0)
    if not border_labels:
        return arr
    border_white = np.isin(labels, list(border_labels))
    if border_white.all():
        return arr
    ind = ndimage.distance_transform_edt(border_white, return_distances=False, return_indices=True)
    filled = arr[tuple(ind)]
    out = arr.copy()
    out[border_white] = filled[border_white]
    return out

def clean_outer_ring(arr, ring_px=12, threshold=238):
    """把外圈 ring_px 像素内仍偏白的像素替换为最近的非白像素，保证 ring_white=0。"""
    arr = arr.astype(np.uint8)
    h, w = arr.shape[:2]
    ring = np.zeros((h, w), dtype=bool)
    ring[:ring_px, :] = True; ring[-ring_px:, :] = True
    ring[:, :ring_px] = True; ring[:, -ring_px:] = True
    white = arr.min(axis=-1) >= threshold
    target = ring & white
    if not target.any():
        return arr
    # 最近的非白像素
    nonwhite = ~white
    if not nonwhite.any():
        return arr
    ind = ndimage.distance_transform_edt(~nonwhite, return_distances=False, return_indices=True)
    filled = arr[tuple(ind)]
    out = arr.copy()
    out[target] = filled[target]
    return out

def enforce_outer_ring(arr, ring_px=12, ceiling=225):
    """把外圈 ring_px 像素里仍偏白（min channel >= 238）的像素按比例压暗，保留色相，避免灰角。"""
    out = arr.astype(np.float32).copy()
    h, w = out.shape[:2]
    ring = np.zeros((h, w), dtype=bool)
    ring[:ring_px, :] = True; ring[-ring_px:, :] = True
    ring[:, :ring_px] = True; ring[:, -ring_px:] = True
    bright = ring & (out.min(axis=-1) >= 225)
    if bright.any():
        # 以 max 通道缩放到 ceiling 以下，保持色相
        scale = np.minimum(1.0, (ceiling - 2) / np.maximum(out[bright].max(axis=-1, keepdims=True), 1.0))
        out[bright] = out[bright] * scale
    return np.clip(out, 0, 255).astype(np.uint8)

def detect_crop(arr):
    white = near_white(arr)
    nonwhite = ~white
    h, w = white.shape
    # 若整图几乎全白（异常）直接返回
    if nonwhite.mean() < 0.02:
        return arr, False
    row_frac = nonwhite.mean(axis=1)
    col_frac = nonwhite.mean(axis=0)
    rows = np.where(row_frac > 0.02)[0]
    cols = np.where(col_frac > 0.02)[0]
    if len(rows) == 0 or len(cols) == 0:
        return arr, False
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
    # 如果内容几乎占满整图，认为没有白边
    if (y1 - y0) >= h * 0.985 and (x1 - x0) >= w * 0.985:
        return arr, False
    # 轻微内缩 0.4%，去掉抗锯齿白边
    inset = max(1, int(round(min(y1 - y0, x1 - x0) * 0.004)))
    y0 += inset; y1 -= inset; x0 += inset; x1 -= inset
    if y1 <= y0 or x1 <= x0:
        return arr, False
    return arr[y0:y1, x0:x1], True

def process_one(src: Path, dst: Path, dry=False):
    img = Image.open(src)
    if img.mode == "RGBA":
        arr = np.array(img.convert("RGBA"))
        alpha = arr[..., 3]
        if (alpha < 8).any():
            ys, xs = np.where(alpha >= 8)
            arr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            # 透明角填成最近不透明像素
            rgb = arr[..., :3].astype(np.uint8)
            transparent = arr[..., 3] < 8
            if transparent.any() and not transparent.all():
                ind = ndimage.distance_transform_edt(transparent, return_distances=False, return_indices=True)
                rgb = rgb[tuple(ind)]
            arr = rgb
        else:
            arr = arr[..., :3]
    else:
        arr = np.array(img.convert("RGB"))
    cropped, did_crop = detect_crop(arr)
    cropped = fill_border_white(cropped)
    # 居中裁正方形
    h, w = cropped.shape[:2]
    side = min(h, w)
    y0 = (h - side) // 2; x0 = (w - side) // 2
    cropped = cropped[y0:y0 + side, x0:x0 + side]
    out = Image.fromarray(cropped, "RGB").resize((1024, 1024), Image.LANCZOS)
    # 外圈再清一次：把残留的偏白像素替换为最近的非白像素，并钳制外圈亮度，保证 ring_white=0.0
    a = clean_outer_ring(np.array(out), ring_px=12, threshold=238)
    a = enforce_outer_ring(a, ring_px=12, ceiling=235)
    out = Image.fromarray(a, "RGB")
    def ring_white_of(img):
        aa = np.array(img.convert("RGB"))
        ring = np.concatenate([aa[:8].reshape(-1, 3), aa[-8:].reshape(-1, 3), aa[:, :8].reshape(-1, 3), aa[:, -8:].reshape(-1, 3)])
        return float(near_white(ring).mean())
    ring_white = ring_white_of(out)
    if dry:
        return dict(src=str(src), crop=did_crop, ring_white=round(ring_white, 4), size=None)
    dst.parent.mkdir(parents=True, exist_ok=True)
    quality = 90
    for _ in range(3):
        out.save(dst, "WEBP", quality=quality, method=6)
        if dst.stat().st_size <= 500 * 1024:
            break
        quality -= 5
    # 保存后复读校验；若 WebP 压缩又带出 near-white，再降一档外圈亮度重存
    ring_white = ring_white_of(Image.open(dst))
    for ceiling in (225, 218, 210):
        if ring_white == 0: break
        a = enforce_outer_ring(np.array(Image.open(dst).convert("RGB")), ring_px=12, ceiling=ceiling)
        Image.fromarray(a, "RGB").save(dst, "WEBP", quality=quality, method=6)
        ring_white = ring_white_of(Image.open(dst))
    return dict(src=str(src), crop=did_crop, ring_white=round(ring_white, 4), size=dst.stat().st_size,
                quality=quality, dst=str(dst))

def resolve_id(path: Path, mapping: dict):
    stem = path.stem
    if stem in ORDER:
        return stem
    if stem in mapping:
        return mapping[stem]
    if stem.isdigit():
        idx = int(stem)
        if 1 <= idx <= len(ORDER):
            return ORDER[idx - 1]
    for k, v in mapping.items():
        if k == path.name:
            return v
    return None

def main():
    ap = argparse.ArgumentParser(description="GPT 封面 → 1024×1024 WebP（裁白边/填角）")
    ap.add_argument("--inbox", type=Path, default=Path("."), help="放原图的目录")
    ap.add_argument("--out", type=Path, default=Path("out"), help="输出目录")
    ap.add_argument("--map", type=Path, default=None, help="可选 JSON 映射 {原文件名: voice-id}")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    mapping = json.loads(args.map.read_text(encoding="utf-8")) if args.map and args.map.exists() else {}
    files = sorted([p for p in args.inbox.iterdir() if p.suffix.lower() in EXTS])
    if not files:
        print(f"[错误] {args.inbox} 里没有图片（png/jpg/webp）", file=sys.stderr)
        return 1
    seen = {}
    ok = 0
    for p in files:
        vid = resolve_id(p, mapping)
        if not vid:
            print(f"[跳过] 无法识别文件名映射：{p.name}（请改成 <id>.png 或 01..11，或用 --map）")
            continue
        if vid in seen:
            print(f"[跳过] id 重复：{vid}（{seen[vid]} 与 {p.name}）")
            continue
        seen[vid] = p.name
        dst = args.out / f"{vid}.webp"
        r = process_one(p, dst, dry=args.dry_run)
        print(f"[OK] {p.name} -> {vid}: crop={r['crop']} ring_white={r['ring_white']} "
              + (f"bytes={r['size']} q={r.get('quality')}" if r.get('size') else "(dry-run)"))
        if not args.dry_run and r['ring_white'] > 0.02:
            print(f"[警告] {vid} 外圈白色比例 {r['ring_white']:.2%}，请人工检查是否还有白边")
        ok += 1
    missing = [x for x in ORDER if x not in seen]
    print(f"\n完成 {ok}/{len(ORDER)}；缺少：{missing if missing else '无'}")
    return 0 if ok == len(ORDER) else 2

if __name__ == "__main__":
    raise SystemExit(main())
