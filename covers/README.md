# WhaleVC 内置音色封面

本目录存放 11 个内置音色的 1024×1024 WebP 封面（`<id>.webp`），当前版本为项目负责人提供的 **「3D 琉璃声波」** 系列（GPT 生成，无文字、无角色立绘、无商标）。

## 当前封面（3D 琉璃声波系列）

- 11 张图统一为「3D 玻璃声波 + 轨道环 + 气泡」视觉，每声一组主色调；
- 原始拼图由项目负责人提供，经 `tools/process_gpt_covers.py` 统一处理：
  1. 裁掉白色圆角外边（含 0.4% 内缩去抗锯齿边）；
  2. 只填充与图像边界连通的白色区域（白角/白边），保留画面内部白色高光；
  3. 居中裁正方形并缩放 1024×1024；
  4. 外圈 12 px 再清一次残留偏白像素，保证 `ring_white = 0.0`；
  5. 输出 WebP（quality 90，>500 KB 自动降 85/80）。
- 单张大小 **51–78 KB**，远小于 500 KB 目标与 App 的 2 MiB 上限。
- 直链：`https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/covers/<id>.webp`
- App 适配：`CoverImageLoader` / `CoverImagePolicy` 接受 HTTPS、PNG/JPEG/WebP、≤2 MiB、源图 ≤8192、解码 ≤1024。

## 版权与许可

- 当前 11 张「3D 琉璃声波」封面由项目负责人提供并授权用于 WhaleVC 内置模型仓；**对外再分发/商用授权以负责人确认为准**。
- 画面为 GPT 生成的原创抽象声波图，不含真人肖像、动漫角色、游戏/品牌 Logo 或第三方图片。
- 旧版程序化「深海声纹 · Voice Orb」封面生成器仍保留在 `tools/gen_covers.py`（CC0-1.0），可作为无 GPT 素材时的 fallback；当前 `covers/` 已替换为 3D 琉璃系列。

## 重新处理（替换封面时）

```bash
# 单张图：文件名用 <id>.png，或 01..11.png，或用 --map mapping.json
python3 tools/process_gpt_covers.py --inbox <原图目录> --out covers

# 旧的程序化 fallback：
python3 tools/gen_covers.py covers
```

`tools/process_gpt_covers.py` 的 `ORDER` 表包含 11 个 id 的顺序；新增音色时同步加一行。
