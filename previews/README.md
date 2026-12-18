# 内置音色试听音频（`previewAudioUrl`）

本目录存放 App「下载前试听」用的 5 秒 `.m4a`（AAC 96 kbps / 48 kHz / 单声道，响度 -16 LUFS）。

## 当前已上线（11 声）

| id | 时长 | 响度（解码后） | 大小 | 来源 |
|---|---:|---:|---:|---|
| `vctk_p226_male` | 5.00 s | -16.10 LUFS | 63,075 B | VCTK p226 |
| `vctk_p274_male` | 5.00 s | -16.10 LUFS | 65,090 B | VCTK p274 |
| `vctk_p280_mature_female` | 5.00 s | -16.09 LUFS | 64,966 B | VCTK p280 |
| `vctk_p323_young_female` | 5.00 s | -16.15 LUFS | 62,870 B | VCTK p323 |
| `vctk_p340_young_female` | 5.00 s | -16.13 LUFS | 64,042 B | VCTK p340 |
| `yinlai_female_gentle` | 5.00 s | -16.08 LUFS | 62,344 B | AISHELL-3 SSB06660088（女） |
| `yinlai_female_bright` | 5.00 s | -16.08 LUFS | 62,544 B | AISHELL-3 SSB06660088（女） |
| `yinlai_male_deep` | 5.00 s | -16.16 LUFS | 63,317 B | AISHELL-3 SSB05900043（男） |
| `yinlai_male_young` | 5.00 s | -16.06 LUFS | 63,651 B | AISHELL-3 SSB05900043（男） |
| `maobailing` | 5.00 s | -15.93 LUFS | 62,242 B | AISHELL-3 SSB06660088（女） |
| `rio` | 5.00 s | -16.13 LUFS | 62,424 B | AISHELL-3 SSB05900043（男） |

- 来源：VCTK 5 声来自 `Nekochu/RVC-VCTK_Voice-sample`（权重 Apache-2.0；数据集 **CSTR VCTK Corpus, CC BY 4.0**，Veaux, Yamagishi & MacDonald, University of Edinburgh）。其余 6 声为真实 RVC 推理输出：输入干声来自 **AISHELL-3（OpenSLR SLR93，Apache-2.0，Beijing Shell Shell Technology Co., Ltd.）**，女声 `SSB06660088.wav`（speaker SSB0666）、男声 `SSB05900043.wav`（speaker SSB0590）；推理在 CPU 上以 RMVPE、protect 0.33、rms_mix_rate 0.25 完成（`maobailing` index_rate 0.6，其余 0.5），输出 48 kHz 单声道 PCM16 WAV。
- 处理：全文件按语音占比/RMS/削波/静音打分选最佳 5.0 秒；10 ms 淡入淡出；ffmpeg 两遍 loudnorm 到 -16 LUFS（TP -2 dB）；AAC 96 kbps。
- 文件头为 ISO BMFF `ftypM4A`，符合 App `PreviewAudioPolicy`（HTTPS 443、≤1 MiB、MP3/M4A）。
- 直链：`https://raw.githubusercontent.com/weijievpl/whale-vc-models/main/previews/<id>.m4a`
- `refF0Hz` 说明：`maobailing` 与 `rio` 的上游未公开原始训练 / 样例干声，保持未设置（`null`）；试听音频是 RVC 变声后的输出，音高跟随输入干声，不能用于反推模型音域，因此不从试听音频测算 `refF0Hz`。

## 许可与署名

试听音频的来源与署名：

> CSTR VCTK Corpus (Veaux, Yamagishi, MacDonald; University of Edinburgh), CC BY 4.0; clips selected from Nekochu/RVC-VCTK_Voice-sample (Apache-2.0).
>
> AISHELL-3 (OpenSLR SLR93), Apache-2.0, Beijing Shell Shell Technology Co., Ltd.; input dry audio SSB06660088.wav (female, speaker SSB0666) and SSB05900043.wav (male, speaker SSB0590); converted with the corresponding WhaleVC built-in RVC models on CPU.
