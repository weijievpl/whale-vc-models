# WhaleVC 鲸变 · 官方内置模型仓库 (`whale-vc-models`)

本仓库作为 **鲸变 WhaleVC** App「内置模型」Tab 的零成本云端目录源（App 默认读取 `https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/catalog.json`）。

## 上架一个新内置音色只需 3 步

1. **上传权重文件到本仓库 GitHub Releases**（单文件最大 2 GB，免费托管；国内加速可同时传一份到魔搭个人公开仓填入 `mirrors.modelscope`）：
   - 上传你的 `.pth`（和可选 `.index`）到新 Release，复制直链 `https://github.com/weijievpl/whale-vc-models/releases/download/<tag>/<file>.pth`。
2. **上传圆角封面图**（推荐正方形 `.webp` / `.jpg`，放到 `covers/<id>.webp`）：
   - 封面直链：`https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/covers/<id>.webp`。
3. **运行 `python3 tools/add_voice.py` 自动算 SHA-256 并写入 `catalog.json`**，推送到 `main` 后，全网鲸变用户切进「内置模型」刷新即可一键下载使用！

## `catalog.json` 条目示例（`schema = 2`）

```json
{
  "schema": 2,
  "updatedAt": "2026-12-14",
  "roles": [
    {
      "id": "demo_voice",
      "name": "示例音色",
      "artifact": "pth",
      "version": "v2",
      "sampleRate": 48000,
      "f0": 1,
      "license": "apache-2.0",
      "attribution": "WhaleVC Official",
      "tags": ["男声", "角色"],
      "coverUrl": "https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/covers/demo_voice.webp",
      "defaultPreset": {
        "pitch": 0,
        "rms": 1.0,
        "index": 0.3,
        "protect": 0.33
      },
      "pth": {
        "url": "https://github.com/weijievpl/whale-vc-models/releases/download/v1/demo_voice.pth",
        "sha256": "0000000000000000000000000000000000000000000000000000000000000000",
        "size": 55192782
      },
      "mirrors": {
        "modelscope": "https://modelscope.cn/models/<owner>/<repo>/resolve/master/demo_voice.pth"
      }
    }
  ]
}
```

## 内置音色封面与试听

- **封面**：`covers/<id>.webp` 为 1024×1024 WebP 封面（单张 51–78 KB），当前为项目负责人提供的「3D 琉璃声波」系列，经 `tools/process_gpt_covers.py` 裁白边/填角/压 WebP 处理（外圈 `ring_white = 0.0`）；不含外部图片/角色/商标。旧版程序化「深海声纹」生成器保留在 `tools/gen_covers.py` 作为 fallback。详见 [`covers/README.md`](covers/README.md)。
- **试听**：`previews/<id>.m4a` 为 4–6 秒整句试听（AAC 96 kbps、-16 LUFS、约 55–70 KB）；当前 11 声全部已上线（VCTK 5 为说话人原声，YinLai 4 + 猫白灵 + Rio 为模型转换示例）。详见 [`previews/README.md`](previews/README.md)。
- **试听来源**：`previewSource` 必须如实填写：`speaker` = 说话人原声录音（不是变声结果），`conversion` = 模型转换结果。App 会照着标在卡片上；不填就显示「没写明」。
- `catalog.json` 的 `coverUrl` / `previewAudioUrl` 均指向 `https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/...`。

> **许可白名单**：`apache-2.0`, `mit`, `bsd-2-clause`, `bsd-3-clause`, `cc0-1.0`, `cc-by-4.0`, `isc`, `unlicense`, `gpl-3.0`, `gpl-3.0-only`, `lgpl-3.0`。
