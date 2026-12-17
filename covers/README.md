# WhaleVC 内置音色封面方案

本目录存放 11 个内置音色的 1024×1024 WebP 封面（`<id>.webp`），由 `tools/gen_covers.py` **程序化生成**，不包含任何外部图片、角色立绘、商标或第三方素材。

## 设计语言：「深海声纹 · Voice Orb」

- **统一底版**：深海底色 + 极光双色渐变 + 细颗粒 + 暗角；所有封面共用同一网格、字号与留白。
- **中央声纹球**：由 96 条水平波形线编织成的发光球体，波形频率与音色的 `refF0Hz` 关联（无 `refF0Hz` 的音色用固定默认频率）；每个音色用独立随机种子，图案不重复。
- **轨道环 + 星点**：一条倾斜的椭圆轨道与稀疏粒子，作为系列识别符号。
- **底部信息区**：音色中文名（Noto Sans CJK SC）、英文副标、`RVC v2 · 40/48 kHz`、`VOICE xx / 11`，不使用「渐变方块 + 大汉字」占位。
- **双色配色**：每个音色一组主色/辅色，冷暖对照，避免 11 张图看起来像同一张换色。

## 版权与许可

- 封面图由 `tools/gen_covers.py` 原创生成，**以 CC0-1.0 公有领域贡献**（可自由使用、修改、再分发，无需署名）。
- 生成时仅栅格化系统自带的开源字体（Noto Sans CJK SC / DejaVu Sans，OFL / Bitstream Vera 许可），**不随仓库分发字体文件**。
- 不包含任何真人肖像、动漫角色、游戏/品牌 Logo 或第三方图片。

## 规格

| 项 | 值 |
|---|---|
| 尺寸 | 1024 × 1024 |
| 格式 | WebP（quality 90, method 6） |
| 单张大小 | 77–95 KB（远小于 App 的 2 MiB 上限） |
| 直链 | `https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/covers/<id>.webp` |
| App 适配 | `CoverImageLoader` / `CoverImagePolicy` 接受 HTTPS、PNG/JPEG/WebP、≤2 MiB、源图 ≤8192、解码 ≤1024 |

## 重新生成

```bash
python3 tools/gen_covers.py covers
# 如系统字体路径不同：
python3 tools/gen_covers.py covers --font-cjk /path/to/NotoSansCJK-Regular.ttc --font-latin /path/to/DejaVuSans.ttf
```

生成脚本内的 `VOICES` 表包含 11 个音色的中文名、英文副标、采样率、序号、主/辅色与 `refF0Hz`；新增音色时同步加一行即可。
