# Doubao-Seed-Audio 1.5｜HTML 动画与多素材混剪配音成片工作流（按需扩展）

> 来源：【开源实测】`orange2ai/seedaudio`（Workflow C & Workflow D）。仅当用户需要把 SeedAudio 1.5 音频与 **HTML Canvas 科普动画** 或 **60–120s 多素材混剪展示视频** 一体化渲染成 1080p MP4 时读取，常规短剧配音/分轨不加载。

---

## 一、Workflow C｜HTML Canvas 科普动画 + SeedAudio 1.5 成片（20–60s）

适用：3Blue1Brown 式数学/科技科普、产品原理演示、数据可视化短视频。

1. **先锁声画分镜表（Beat Sheet）：** 划分 4–6 幕，精确对齐每一幕的 `[起s:止s]`、视觉高光动作、口播台词（遵守中文 4.0–5.3 字/秒或慢速 2.2–3.5 字/秒）与卡点 SFX/BGM 切换。
2. **并行产出 Prompt 与确定性 HTML 舞台：**
   - 写出五段式 SeedAudio 1.5 提示词，并用 `python tools/check_audio15.py` 验过；
   - 构建 `1920x1080` Canvas 舞台页，所有动画由纯函数 `renderFrame(t)` 驱动（**严禁基于帧增量物理模拟**，防无头渲染漂移）；支持 `?export=1`（隐藏 HUD）、`?sub=0`（关字幕）、`?t=12.5`（跳转秒数），暴露 `window.__STAGE__ = { duration, renderAt(t) }`，并支持浏览器拖拽 `.wav/.mp3` 实时预览。
3. **音频收片审计与波形对齐（关键踩坑点）：**
   - **裁掉平台尾音：** SeedAudio 生成物尾部常附带 **1–1.5s 平台水印/静音尾音**（如 30s 实出 31.5s），务必用 `ffprobe` 核查时长，精准裁切至目标时长并加 `0.3s–0.4s` 淡出；
   - **微调视觉卡点：** AI 语音起拍可能较预设偏移 `±0.5–1.5s`，根据实际波形能量峰或 SRT/JSONL 字级时间戳回调 HTML 中的触发秒数 `t`。
4. **逐帧渲染与抽检：** 通过 Chrome DevTools Protocol（CDP）逐帧抓图 + FFmpeg 合成 H.264/AAC 1080p MP4，抽 4–6 个转场关键帧检查字幕截断与 HUD 残留。

---

## 二、Workflow D｜多素材混剪介绍短视频（60–120s · 零黑屏双模态导出）

适用：把多段实拍/AIGC 视频切片、A/B 重配对比、纯音频波形卡与主讲口播混剪成高质感作品集或产品发布短片。

1. **口播与混音母带（`master.m4a` + `timeline.json`）：**
   - 6 幕节奏：开场钩子 → 双屏演示 → A/B 对比 → 声画同步高光 → 纯音频波形卡 → 结尾 CTA；每个真实演示切片给足 **5–8 秒**，翻配对比务必播放已翻译目标语种段落；
   - 背景音乐与转场 Whoosh **仅垫在主讲口播下**，切到演示切片原声时 BGM 彻底退净。
2. **预解码帧序列消灭无头黑屏（核心机制）：**
   - 无头 Chrome 导出时直接 seek `<video>.currentTime` 极易出黑框或冻帧，且未播视频停在第 0 帧常是黑屏淡入；
   - 预处理先用 FFmpeg `blackdetect` 自动查修片头黑帧（不改时长），再抽为确定性 **30fps JPEG 帧序列**（`assets/frames/<id>/%04d.jpg`）并挑中段高光静帧作 `poster`（`assets/posters/<id>.jpg`）。
3. **双模态 HTML 舞台：**
   - **浏览器交互审片模式：** 播真 `<video>` 与 `master.m4a` 同步，未播卡片显示精选高光静帧 `poster`；
   - **导出模式（`?export=1`）：** 隐藏全部 `<video>`，通过 `preloadAll()` + `renderAtAsync(t)` 按帧换图并 `await img.decode()`；另提供 `renderCoverAsync(t)` 隐藏 HUD/字幕截取干净封面并写入 MP4 `attached_pic` 封面流。
4. **验收三查：** `ffprobe` 查 `h264 1920x1080 + aac + mjpeg(attached_pic=1)` → `tile=4x4` 缩略图拼版查全片零黑框 → 核验封面图无字幕杂物。

> 完整开源脚手架（`html-stage-template.html`、`prep_showcase_clips.py`、`render_html_video.py`）参见 GitHub `orange2ai/seedaudio`；原始工作流文档已归档于 `原始素材/audio-seed15/orange2ai-seedaudio/`。
