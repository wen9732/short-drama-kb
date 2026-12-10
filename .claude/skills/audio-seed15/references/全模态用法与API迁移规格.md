# Doubao-Seed-Audio 1.5｜全模态用法、参数规格与 1.0→1.5 迁移手册

> 来源：【官方1.5】火山方舟《Seed-Audio 1.5 教程》与《从 Seed Audio 1.0 迁移到 1.5》。专注 1.5 工程能力、输入输出限制、固定音色注册与接口变更，不重复 1.0 已有内容。

---

## 一、模型标识与接口总览

- **Model ID：** `doubao-seed-audio-1-5-261128`（非流式，不适合实时对话；实时对话用豆包语音合成 2.0 WebSocket）。
- **统一接口：** `POST https://ark.cn-beijing.volces.com/api/v3/contents/generations`（火山方舟 Content Generation API，与 Seedance 2.5 共用同一 `$ARK_API_KEY`）。
- **鉴权方式：** `Authorization: Bearer $ARK_API_KEY`。
- **限流说明：** 同一主账号下同步接口最大 **RPM 120**、最大 **并发 5**；视频翻配任务耗时为 **10 分钟级**，需调大超时时间。
- **URL 有效期：** 生成的音频/视频/字幕 URL 均保存 **24 小时**，最多下载 **100 次**，不再返回 Base64，须及时转存。

---

## 二、四大任务模式与 `content[].role` 判定规则

> **硬规：** 除纯文生音频的 `text` 元素外，每个素材必须显式指定 `content[].role`（无默认值）；单次请求只能对应一种任务，混用不同任务的 `role` 直接报错。

| 任务类型 | `content[].role` | 输入组合 | 输出产物 |
|---|---|---|---|
| **1. 文生音频（T2A）** | 不传 `role`（仅 `type=text`） | 提示词（必须含台词） | 1 段音频（≤6 min）；可选 `subtitles.srt`（句级）/ `subtitles.jsonl`（字级） |
| **2. 多模态参考生音频** | `reference_audio` / `reference_video` / `reference_image` | 提示词 + 四选一：<br>① 1 张图片（TI2A）<br>② 1 段视频（TV2A）<br>③ ≤6 段音频（TA2A）<br>④ 1 段视频 + ≤6 段音频（TAV2A） | 1 段音频（≤6 min）；可选字幕；TV2A/TAV2A 可选 `include: ["video_url"]` 直出配音视频 |
| **3. 音频分轨** | `separate_audio` | 提示词 + 1 段音频 | 最多 6 条等长音轨（单轨 ≤6 min，多轨累计 ≤36 min）；每条带 `type`（`speaker`/`sfx`/`bgm`/`composite`）与 `description` |
| **4. 视频翻配** | `dubbing_video` | 1 段带音轨视频 + `dubbing_config`（**不传提示词/图片/音频**） | 1 段翻配音频；可选 `video_url`、译文字幕（`subtitles.*`）与原文字幕（`subtitles_source.*`，均为句级） |

### 典型联动用法（Seedance 2.5 → Seed-Audio 1.5）
1. **AIGC 视频补全音轨（TV2A / TAV2A）：** 把 `Seedance 2.5` 输出的无背景音乐视频直接作为 `reference_video`，再叠加角色参考音频（`reference_audio`），按画面切点一次性重配对白、拟音与配乐，通过 `include: ["video_url"]` 直出成品。
2. **多语种一键出海翻配（视频翻配）：**
   - **自动翻译配音：** 传入 `dubbing_config.target_language`，可用 `glossaries`（最多 20 对）指定术语词（`source ≠ target`）或热词（`source = target`）。
   - **按自定义字幕配音：** 传入 `dubbing_config.custom_subtitle`（仅支持 UTF-8 编码 SRT 的 URL/TOS URI，不支持 Base64；单条字幕时长 ≤15s；不能负数/乱序/重叠/超视频时长；与 `glossaries` 互斥）。模型不改词、不重排时间轴、不压速。
   - **免费 4 档人声增强（`dubbing_config.dialogue_enhancement`）：** `off`（默认，棚拍干声）/ `low`（轻压背景）/ `medium`（有人声压背景、停顿恢复）/ `high`（嘈杂外景大幅压背景保人声）。

---

## 三、固定音色体系（连载短剧防音色漂移）

在多模态参考（TA2A / TAV2A）中，可将固定音色填入 `content[].audio_url.url`（`role: "reference_audio"`），与普通参考音频共享 **≤6 段** 额度：
1. **平台预置精品音色：** `speaker://<SPEAKER_ID>`（复用豆包语音合成模型 2.0 音色列表，如 `speaker://zh_female_vv_uranus_bigtts`）。
2. **自有音色注册（Files API）：**
   - 调用 `POST https://ark.cn-beijing.volces.com/api/v3/files`，传 `purpose=voice`、`model=doubao-seed-audio-1-5-261128`、`file=@sample.wav`（`wav`/`mp3`，≤15MB，2–30s）、`description=...`、`expire_at=-1`；
   - 拿到 `file-v-xxx` 后以 **`file://<FILE_ID>`** 引用；单账号最多注册 **1000 个**音色文件（受 20GB 总容量限制），删除或过期立即失效。

---

## 四、输入与输出硬规格上限

### 1. 输入限制
- **文本提示词：** 最长 **10,000 字符**（超长自动截断），每次最多 1 条；生成任务**必须指定具体台词**，不支持纯音乐。
- **参考音频（参考生成）：** `wav` / `mp3`，单文件 ≤15MB，时长 `[2, 30]s`，最多 6 段（含音色 ID），总时长 ≤180s；支持 URL 或 Base64（请求体总限 128MB）。
- **待分轨音频（音频分轨）：** `wav` / `mp3`，仅 1 段，≤90MB，时长 `[2, 360]s`（官方建议长音频切 **45–60s** 逐段分轨效果最佳）。
- **参考图片（TI2A）：** `jpeg/png/webp/bmp/tiff/gif/heic/heif`，仅 1 张，≤10MB，宽高比 `[0.4, 2.5]`，边长 `[300, 6000]px`；**不能与音频或视频同时传入**。
- **参考/翻配视频：** `mp4` / `mov`，仅 1 段，URL（HTTP/HTTPS ≤200MB；同账号授权 TOS URI ≤1GB）；分辨率 360p–1080p，时长 **`[4, 360]s`**，帧率 **`[12, 60] FPS`**，宽高比 `[0.4, 2.5]`，边长 `[300, 6000]px`，**总像素（宽×高）必须在 `[172800, 2086876]` 区间内**。

### 2. 输出配置参数
- **`output_format`：** `wav`（默认）/ `mp3` / `pcm` / `ogg_opus`。
- **`audio_config.sample_rate`：** `wav/mp3/pcm` 支持 `8000 / 16000 / 24000 / 32000 / 44100（默认）/ 48000`（**不再支持 1.0 的 40000**）；`ogg_opus` 仅支持 `48000`。
- **语音调节（仅 T2A 与多模态参考支持，分轨与翻配不支持）：**
  - `speech_rate`：`[-50, 100]`（0.5x ~ 2x，默认 0；**输出成品视频时严禁传入，防音画不同步！**）；
  - `loudness_rate`：`[-50, 100]`（默认 0）；`pitch_rate`：`[-12, 12]`（默认 0）。
- **`include`：** 可选 `video_url`、`subtitles.srt`、`subtitles.jsonl`、`subtitles_source.srt`、`subtitles_source.jsonl`。
- **`watermark`：** 布尔值（默认 `false`；`true` 时在结尾添加音频节奏水印）。

---

## 五、支持语种清单

- **生成场景（21 种）：** 中 `zh`、英 `en`、日 `ja`、韩 `ko`、墨西哥西语 `es-MX`、德 `de`、法 `fr`、巴葡 `pt-BR`、泰 `th`、印尼 `id`、越南 `vi`、马来 `ms`、阿语 `ar`、西班牙西语 `es-ES`、葡葡 `pt-PT`、菲律宾 `fil`、意 `it`、俄 `ru`、荷 `nl`、波兰 `pl`、土耳其 `tr`。支持英音/美音/印度英语等口音，**不支持纯方言**。
- **视频翻配（中/英源 → 30 目标语种）：** 在上述 21 种基础上，额外增加 瑞典 `sv`、芬兰 `fi`、丹麦 `da`、挪威 `no`、捷克 `cs`、匈牙利 `hu`、希腊 `el`、罗马尼亚 `ro`、印地语 `hi`。

---

## 六、从 Seed Audio 1.0 迁移到 1.5 核心对照

| 维度 | Seed Audio 1.0（OpenSpeech） | Seed Audio 1.5（火山方舟） |
|---|---|---|
| 接口与鉴权 | `openspeech.bytedance.com/api/v3/tts/create` ＋ `X-Api-Key` | `ark.cn-beijing.volces.com/api/v3/contents/generations` ＋ `Bearer $ARK_API_KEY` |
| 模型名 | `seed-audio-1.0` | `doubao-seed-audio-1-5-261128` |
| 文本与素材结构 | 顶层 `text_prompt`（≤3000 字）+ `references[]`（1 图或 3 音频） | 统一 `content[]`（文本 ≤10000 字）+ 必填 `type` & `role`（1 图 / 1 视频 + 6 音频） |
| 最长输出时长 | 2 分钟 | **6 分钟**（分轨多轨累计 ≤36 分钟） |
| 格式与采样率 | `audio_config.format`，默认 `40000Hz` | 顶层 `output_format`，默认 `44100Hz`（废除 40000） |
| 字幕与水印 | `audio_config.enable_subtitle` 内嵌对象；`watermark.aigc_watermark` | `include[]` 返回 SRT/JSONL 文件；顶层 `watermark` 布尔值（移除客户端隐式元数据） |
| 响应与计费 | 返回 Base64 `audio` + 2h 有效 `url`；`original_duration`（秒 Float） | 仅返回 24h 有效 `content.audios[].url`；`usage.duration_ms`（毫秒 Int）；资源包余额不互通 |
