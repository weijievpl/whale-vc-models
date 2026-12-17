# 内置音色试听音频（`previewAudioUrl`）

本目录存放 App「下载前试听」用的 5 秒 `.m4a`（AAC 96 kbps / 48 kHz / 单声道，响度 -16 LUFS）。

## 当前已上线（5 声，VCTK）

| id | 时长 | 响度（解码后） | 大小 | 来源 |
|---|---:|---:|---:|---|
| `vctk_p226_male` | 5.00 s | -16.10 LUFS | 63,075 B | VCTK p226 |
| `vctk_p274_male` | 5.00 s | -16.10 LUFS | 65,090 B | VCTK p274 |
| `vctk_p280_mature_female` | 5.00 s | -16.09 LUFS | 64,966 B | VCTK p280 |
| `vctk_p323_young_female` | 5.00 s | -16.15 LUFS | 62,870 B | VCTK p323 |
| `vctk_p340_young_female` | 5.00 s | -16.13 LUFS | 64,042 B | VCTK p340 |

- 来源：`Nekochu/RVC-VCTK_Voice-sample`（权重 Apache-2.0；数据集 **CSTR VCTK Corpus, CC BY 4.0**，Veaux, Yamagishi & MacDonald, University of Edinburgh）。
- 处理：全文件按语音占比/RMS/削波/静音打分选最佳 5.0 秒；10 ms 淡入淡出；ffmpeg 两遍 loudnorm 到 -16 LUFS（TP -2 dB）；AAC 96 kbps。
- 文件头为 ISO BMFF `ftypM4A`，符合 App `PreviewAudioPolicy`（HTTPS 443、≤1 MiB、MP3/M4A）。
- 直链：`https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/previews/<id>.m4a`

## 待补（6 声）

`yinlai_female_gentle`、`yinlai_female_bright`、`yinlai_male_deep`、`yinlai_male_young`、`maobailing`、`rio` 的上游仓库没有官方试听干声；待用同一句 5 秒无版权干声跑模型生成真实变声试听后，再补 `previewAudioUrl`。

## 许可与署名

试听音频来自 VCTK（CC-BY-4.0）。分发/使用时请保留：
> CSTR VCTK Corpus (Veaux, Yamagishi, MacDonald; University of Edinburgh), CC BY 4.0; clips selected from Nekochu/RVC-VCTK_Voice-sample (Apache-2.0).
