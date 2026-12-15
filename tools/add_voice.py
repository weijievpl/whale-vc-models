#!/usr/bin/env python3
"""一键计算本地 .pth/.index 的 SHA-256 与体积，并安全写入 catalog.json（schema=2）。"""
import argparse
import datetime
import hashlib
import json
import pathlib
import re

ALLOWED_LICENSES = {
    "apache-2.0", "mit", "bsd-2-clause", "bsd-3-clause", "cc0-1.0",
    "cc-by-4.0", "isc", "unlicense", "gpl-3.0", "gpl-3.0-only", "lgpl-3.0",
}

def file_meta(path: pathlib.Path, url: str) -> dict:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
            size += len(chunk)
    if not url.startswith("https://"):
        raise ValueError(f"URL 必须以 https:// 开头: {url}")
    return {"url": url, "sha256": h.hexdigest(), "size": size}

def main():
    p = argparse.ArgumentParser(description="向 WhaleVC catalog.json 添加或更新一个内置音色条目")
    p.add_argument("--id", required=True, help="唯一角色目录名（仅字母数字下划线连字符）")
    p.add_argument("--name", required=True, help="App 内展示的音色名称")
    p.add_argument("--pth", required=True, type=pathlib.Path, help="本地 .pth 权重路径")
    p.add_argument("--pth-url", required=True, help="Release 上的 .pth HTTPS 直链")
    p.add_argument("--index", type=pathlib.Path, help="可选：本地 .index 路径")
    p.add_argument("--index-url", help="可选：Release 上的 .index HTTPS 直链")
    p.add_argument("--cover-url", help="可选：封面图片 HTTPS 直链")
    p.add_argument("--tags", help="可选：逗号分隔的分类标签（推荐：男声,女声,角色）")
    p.add_argument("--mirror-modelscope", help="可选：魔搭镜像直链（国内加速）")
    p.add_argument("--version", default="v2", choices=["v1", "v2"])
    p.add_argument("--sample-rate", type=int, default=48000, choices=[32000, 40000, 48000])
    p.add_argument("--license", default="apache-2.0")
    p.add_argument("--pitch", type=int, default=0)
    p.add_argument("--rms", type=float, default=1.0)
    p.add_argument("--index-rate", type=float, default=0.3)
    p.add_argument("--protect", type=float, default=0.33)
    p.add_argument("--attribution", default="WhaleVC Official")
    p.add_argument("--catalog", type=pathlib.Path, default=pathlib.Path("catalog.json"))
    args = p.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", args.id):
        raise SystemExit(f"非法 id: {args.id}")
    lic = args.license.strip().lower()
    if lic not in ALLOWED_LICENSES:
        raise SystemExit(f"license 不在允许的 SPDX 白名单内: {lic}")

    entry = {
        "id": args.id,
        "name": args.name,
        "artifact": "pth",
        "version": args.version,
        "sampleRate": args.sample_rate,
        "f0": 1,
        "license": lic,
        "attribution": args.attribution,
        "defaultPreset": {
            "pitch": max(-24, min(24, args.pitch)),
            "rms": round(max(0.0, min(1.0, args.rms)), 3),
            "index": round(max(0.0, min(1.0, args.index_rate)), 3),
            "protect": round(max(0.0, min(1.0, args.protect)), 3),
        },
        "pth": file_meta(args.pth, args.pth_url),
    }
    if args.tags:
        tags = []
        for raw in args.tags.replace("，", ",").split(","):
            t = raw.strip()
            if t and t not in tags:
                tags.append(t)
        if tags:
            entry["tags"] = tags
    if args.index:
        if not args.index_url:
            raise SystemExit("指定 --index 时必须同时指定 --index-url")
        entry["index"] = file_meta(args.index, args.index_url)
    if args.cover_url:
        if not args.cover_url.startswith("https://"):
            raise SystemExit("cover-url 必须以 https:// 开头")
        entry["coverUrl"] = args.cover_url
    if args.mirror_modelscope:
        entry["mirrors"] = {"modelscope": args.mirror_modelscope}

    if args.catalog.exists():
        data = json.loads(args.catalog.read_text(encoding="utf-8"))
    else:
        data = {"schema": 2, "roles": []}

    roles = [r for r in data.get("roles", []) if r.get("id") != args.id]
    roles.append(entry)
    data["schema"] = 2
    data["updatedAt"] = datetime.date.today().isoformat()
    data["roles"] = roles
    args.catalog.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已写入 {args.id} ({args.name}) -> {args.catalog}，当前共 {len(roles)} 个内置音色")

if __name__ == "__main__":
    main()
