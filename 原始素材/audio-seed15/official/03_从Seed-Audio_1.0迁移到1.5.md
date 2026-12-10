Seed Audio 1.5 是新一代音频生成模型，在生成时长、语种支持、参考素材数量等方面进一步升级，并新增参考视频生音频、音频分轨、视频翻配等能力。

Seed Audio 1.5 通过火山方舟 Content Generation API 调用，与 Seed Audio 1.0 使用的 OpenSpeech 接口不同。本文面向希望从 Seed Audio 1.0 升级使用 Seed Audio 1.5 的用户，介绍接口、鉴权、请求与响应字段等变化，帮助您完成业务迁移。

# Seed Audio 1.5 核心优势

相较于 Seed Audio 1.0，Seed Audio 1.5 提升了长音频、多语种和多参考素材生成能力，并新增了视频参考、音频分轨和视频翻配等任务类型。

|模型能力 | |Seed Audio 1.0 |Seed Audio 1.5 |
|---|---|---|---|
|文生音频 ||● |● |
|多模态参考生音频 |文本 + 音频 |● |● |
||文本 + 图片 |● |● |
||文本 + 视频 |— |● |
||文本 + 音频 + 视频 |— |● |
|音频分轨 ||— |●，最多输出 6 条音轨；支持人声、音效、背景音乐和复合轨 |
|视频翻配 ||— |●，支持自动翻译配音或按目标语言字幕配音；可选输出翻配视频、原文字幕和目标语言字幕 |
|参考素材数量上限 ||1 张图片或 3 段音频 |1 张图片、最多 6 段音频（总时长不超过 180 秒）、1 段视频，注意图片不能与音频或视频同时传入 |
|提示词长度上限 ||3000 字符 |10000 字符 |
|输出音频时长 ||最长 2 分钟 |最长 6 分钟 |
|支持语种 ||20 种 |生成场景 21 种；视频翻配支持中 / 英源视频翻配至 30 个目标语种 |
|字幕输出 |返回格式 |内嵌字幕对象 |SRT 或 JSONL 字幕文件；视频翻配可返回源语言字幕和目标语言字幕 |
||时间戳粒度 |句级和字/词级时间戳 |SRT 为字幕条目级/句级时间轴；JSONL 在参考生成场景提供字级时间戳，在视频翻配场景提供句级时间戳 |

# 示例对比

本节以文生音频和参考音频生音频场景为例，对比 Seed Audio 1.5 和 Seed Audio 1.0 两个模型在请求与响应结构的区别。更多 Seed Audio 1.5 的使用示例请参见 [Seed-Audio 1.5 教程](https://ark.volcengine.com/region:cn-beijing/docs/seed-audio-1-5)。

**文生音频**

|Seed Audio 1.0 |Seed Audio 1.5 |
|---|---|
|请求示例<br><br>```Bash```<br>```curl https://openspeech.bytedance.com/api/v3/tts/create \```<br>```  -H "Content-Type: application/json" \```<br>```  -H "X-Api-Key: $SEED_AUDIO_1_0_API_KEY" \```<br>```  -d '{```<br>```  "model": "seed-audio-1.0",```<br>```  "text_prompt": "女声清晰自然地说道：欢迎体验音频生成。时长约 5 秒，无背景音乐。",```<br>```  "audio_config": {```<br>```    "format": "wav",```<br>```    "sample_rate": 44100```<br>```  },```<br>```  "watermark": {```<br>```    "aigc_watermark": true```<br>```  }```<br>```}'```<br>``````<br>``````<br>``````<br> |请求示例<br><br>```Bash```<br>```curl https://ark.cn-beijing.volces.com/api/v3/contents/generations \```<br>```  -H "Content-Type: application/json" \```<br>```  -H "Authorization: Bearer $ARK_API_KEY" \```<br>```  -d '{```<br>```  "model": "doubao-seed-audio-1-5-261128",```<br>```  "content": [```<br>```    {```<br>```      "type": "text",```<br>```      "text": "女声清晰自然地说道：欢迎体验音频生成。时长约 5 秒，无背景音乐。"```<br>```    }```<br>```  ],```<br>```  "output_format": "wav",```<br>```  "audio_config": {```<br>```    "sample_rate": 44100```<br>```  },```<br>```  "watermark": true```<br>```}'```<br> |
|响应示例<br><br>```HTTP```<br>```status: 200```<br>```X-Tt-Logid: 2026070219553428A01BE5CBAB2D831E92```<br>``````<br>```{```<br>```  "audio": "<BASE64_AUDIO>",```<br>```  "duration": 5.0,```<br>```  "original_duration": 5.0,```<br>```  "url": "https://example.com/generated/audio.wav"```<br>```}```<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br> |响应示例<br><br>```JSON```<br>``````<br>``````<br>``````<br>```{```<br>```  "id": "<REQUEST_ID>",```<br>```  "model": "<ACTUAL_MODEL_VERSION>",```<br>```  "content": {```<br>```    "audios": [```<br>```      {```<br>```        "url": "https://example.com/generated/audio.wav"```<br>```      }```<br>```    ]```<br>```  },```<br>```  "output_format": "wav",```<br>```  "audio_config": {```<br>```    "sample_rate": 44100```<br>```  },```<br>```  "created": 1779348818,```<br>```  "usage": {```<br>```    "duration_ms": 5000,```<br>```    "final_duration_ms": 5000```<br>```  }```<br>```}```<br> |

**参考音频生音频**

|Seed Audio 1.0 |Seed Audio 1.5 |
|---|---|
|请求示例<br><br>```Bash```<br>```curl https://openspeech.bytedance.com/api/v3/tts/create \```<br>```  -H "Content-Type: application/json" \```<br>```  -H "X-Api-Key: $SEED_AUDIO_1_0_API_KEY" \```<br>```  -d '{```<br>```  "model": "seed-audio-1.0",```<br>```  "text_prompt": "用 @音频1 的音色朗读：欢迎体验音频生成",```<br>```  "references": [```<br>```    {```<br>```      "audio_url": "https://example.com/reference.wav"```<br>```    }```<br>```  ],```<br>```  "audio_config": {```<br>```    "format": "wav",```<br>```    "sample_rate": 44100```<br>```  }```<br>```}'```<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br> |请求示例<br><br>```Bash```<br>```curl https://ark.cn-beijing.volces.com/api/v3/contents/generations \```<br>```  -H "Content-Type: application/json" \```<br>```  -H "Authorization: Bearer $ARK_API_KEY" \```<br>```  -d '{```<br>```  "model": "doubao-seed-audio-1-5-261128",```<br>```  "content": [```<br>```    {```<br>```      "type": "audio_url",```<br>```      "audio_url": {```<br>```        "url": "https://example.com/reference.wav"```<br>```      },```<br>```      "role": "reference_audio"```<br>```    },```<br>```    {```<br>```      "type": "text",```<br>```      "text": "用 @音频1 的音色朗读：欢迎体验音频生成"```<br>```    }```<br>```  ],```<br>```  "output_format": "wav",```<br>```  "audio_config": {```<br>```    "sample_rate": 44100```<br>```  }```<br>```}'```<br> |
|响应示例<br><br>```HTTP```<br>```status: 200```<br>```X-Tt-Logid: 2026070219553428A01BE5CBAB2D831E92```<br>``````<br>```{```<br>```  "audio": "<BASE64_AUDIO>",```<br>```  "duration": 3.2,```<br>```  "original_duration": 3.2,```<br>```  "url": "https://example.com/generated/audio.wav"```<br>```}```<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br>``````<br> |响应示例<br><br>```JSON```<br>``````<br>``````<br>``````<br>```{```<br>```  "id": "<REQUEST_ID>",```<br>```  "model": "<ACTUAL_MODEL_VERSION>",```<br>```  "content": {```<br>```    "audios": [```<br>```      {```<br>```        "url": "https://example.com/generated/audio.wav"```<br>```      }```<br>```    ]```<br>```  },```<br>```  "output_format": "wav",```<br>```  "audio_config": {```<br>```    "sample_rate": 44100```<br>```  },```<br>```  "created": 1779348818,```<br>```  "usage": {```<br>```    "duration_ms": 3200,```<br>```    "final_duration_ms": 3200```<br>```  }```<br>```}```<br> |

# 关键变更点

## 接口地址与鉴权

Seed Audio 1.5 和 Seed Audio 1.0 采用不同的 API 接口，对应的请求地址和鉴权方式有所区别，详见下表。

|项目 |Seed Audio 1.0 |Seed Audio 1.5 |
|---|---|---|
|请求地址 |`POST https://openspeech.bytedance.com/api/v3/tts/create` |`POST https://ark.cn-beijing.volces.com/api/v3/contents/generations` |
|鉴权 |* 新版:`X-Api-Key: <API_KEY>`<br><br>* 旧版: `X-Api-App-Id` 和 `X-Api-Access-Key` |`Authorization: Bearer $ARK_API_KEY`<br><br>> 访问 [API Key 管理页面](https://ark.volcengine.com/region:cn-beijing/apikey) 获取 API Key。 |

## 计费与用量

本节说明 Seed Audio 1.5 和 Seed Audio 1.0 计费与用量的变化。

* Seed Audio 1.0 使用 `original_duration` 记录计费用量，单位为秒。Seed Audio 1.5 使用 `usage.duration_ms` 记录计费用量时长，单位为毫秒。

* Seed Audio 1.0 和 Seed Audio 1.5 分属不同的服务。Seed Audio 1.0 的资源包余额、免费额度和限流配置不会自动迁移到 Seed Audio 1.5。Seed Audio 1.5 的最终计费方式、价格和免费额度以正式计费文档及控制台展示为准。

## 字段映射表

下表仅列出 Seed Audio 1.5 和 Seed Audio 1.0 模型之间存在变化、新增或删除的请求和响应字段。完整字段说明参见 [Seed Audio 1.0 API 文档](https://docs.volcengine.com/docs/6561/2550782?lang=zh) 和 [音频生成 API](https://ark.volcengine.com/region:cn-beijing/docs/generate-audio-api)。

**请求字段**

|Seed Audio 1.0 |Seed Audio 1.5 |变更类型 |概述 |
|---|---|---|---|
|`model` |`model` |取值调整 |* 1.0：使用 `seed-audio-1.0`。<br><br>* 1.5：使用 `doubao-seed-audio-1-5-261128`。 |
|`references` |`content` |结构调整 |* 1.0：使用可选的 `references` 数组传入参考素材，并通过 `text_prompt` 中的 `@音频N` 按顺序引用参考音频。<br><br>* 1.5：使用必填的 `content` 数组统一传入文本和参考素材，并通过 `type` 区分内容类型。 |
|`text_prompt` |`content[].text` |结构调整 |* 1.0：使用顶层 `text_prompt` 传入提示词，长度上限为 3000 字符。<br><br>* 1.5：使用 `content` 数组中的文本元素传入提示词，长度上限提升至 10000 字符；视频翻配场景不传文本。 |
|无 |`content[].type` |新增字段 |1.5 新增 `type` 字段，用于声明输入内容类型，支持 `text`、`image_url`、`video_url` 和 `audio_url`。 |
|无 |`content[].role` |新增字段 |1.5 新增 `role` 字段。除文生音频的文本元素外，每个素材都必须显式指定 `role`：多模态参考生音频按素材类型设置为 `reference_audio`、`reference_image` 或 `reference_video`；音频分轨和视频翻配分别设置为 `separate_audio` 和 `dubbing_video`。 |
|`references[].audio_url` |`content[].audio_url.url` |结构调整 |* 1.0：在 `references[].audio_url` 中传入音频 URL。支持 WAV、MP3、PCM 和 OGG_OPUS；单段时长不超过 30 秒、大小不超过 10 MB，最多传入 3 段。<br><br>* 1.5：在 `content[].audio_url.url` 中传入音频 URL。仅支持 WAV 和 MP3；单段时长为 2～30 秒、大小不超过 15 MB，最多传入 6 段且总时长不超过 180 秒。 |
|`references[].audio_data` |`content[].audio_url.url` |结构调整 |* 1.0：使用独立的 `audio_data` 字段传入 Base64 音频，音频限制与 `references[].audio_url` 相同。<br><br>* 1.5：在 `content[].audio_url.url` 中传入 Base64 音频。音频限制与 URL 方式相同。 |
|`references[].speaker` |`content[].audio_url.url` |取值调整 |* 1.0：直接传入音色 ID，且 `speaker`、`audio_data`、`audio_url` 三者互斥。<br><br>* 1.5：平台预置精品音色使用 `speaker://<SPEAKER_ID>` URI 传入；自有音色可通过 Files API 上传并使用 `file://<FILE_ID>` URI 传入；音色 ID 与音频 URL 共同占用最多 6 段参考音频额度。 |
|`references[].image_url` |`content[].image_url.url` |结构调整 |* 1.0：在 `references[].image_url` 中传入图片 URL。支持 JPEG、PNG 和 WebP；最多传入 1 张图片，大小不超过 10 MB，且不能与参考音频混用。<br><br>* 1.5：在 `content[].image_url.url` 中传入图片 URL。支持 JPEG、PNG、WebP、BMP、TIFF、GIF、HEIC 和 HEIF；最多传入 1 张图片，大小不超过 10 MB，Base64 输入受请求体 128 MB 限制，且图片不能与音频或视频同时传入。 |
|`references[].image_data` |`content[].image_url.url` |结构调整 |* 1.0：使用独立的 `image_data` 字段传入 Base64 图片，图片限制与 `references[].image_url` 相同。<br><br>* 1.5：在 `content[].image_url.url` 中传入 Base64 图片，图片限制与 URL 方式相同。 |
|无 |`content[].video_url.url` |新增字段 |1.5 新增视频输入能力。通过 HTTP / HTTPS URL 或 TOS URI 传入 1 段 MP4 或 MOV 视频，并通过 `content[].role` 区分视频参考和视频翻配任务；视频时长为 4～360 秒。 |
|`audio_config.format` |`output_format` |结构调整 |* 1.0：在 `audio_config.format` 中指定输出格式。<br><br>* 1.5：使用顶层 `output_format` 指定输出格式。 |
|`audio_config` |`audio_config` |必填性调整 |* 1.0：通过 `audio_config` 配置输出参数。<br><br>* 1.5：`audio_config` 及其子字段均可省略，省略时使用默认值。 |
|`audio_config.sample_rate` |`audio_config.sample_rate` |取值调整 |* 1.0：字段名和类型不变；WAV 和 PCM 的默认值为 `40000`。<br><br>* 1.5：字段名和类型不变；WAV 和 PCM 的默认值为 `44100`，且不再支持 `40000`。 |
|`audio_config.speech_rate` |`audio_config.speech_rate` |适用场景调整 |* 1.0 和 1.5 的字段名、类型和取值范围一致。<br><br>* 1.5：文生音频和多模态参考生音频支持该字段，音频分轨和视频翻配不支持。 |
|`audio_config.loudness_rate` |`audio_config.loudness_rate` |适用场景调整 |* 1.0 和 1.5 的字段名、类型和取值范围一致。<br><br>* 1.5：文生音频和多模态参考生音频支持该字段，音频分轨和视频翻配不支持。 |
|`audio_config.pitch_rate` |`audio_config.pitch_rate` |适用场景调整 |* 1.0 和 1.5 的字段名、类型和取值范围一致。<br><br>* 1.5：文生音频和多模态参考生音频支持该字段，音频分轨和视频翻配不支持。 |
|`audio_config.enable_subtitle` |`include` |类型调整 |* 1.0：使用 `audio_config.enable_subtitle` 布尔值开关控制字幕返回。<br><br>* 1.5：使用 `include` 字符串数组声明返回 SRT 或 JSONL 字幕文件。 |
|无 |`include` |新增字段 |1.5 新增通过 `include` 声明附加产物的能力。文生音频、多模态参考生音频和视频翻配任务支持返回 `subtitles.srt`、`subtitles.jsonl`；参考视频生音频和视频翻配任务支持返回 `video_url`；视频翻配任务还支持返回 `subtitles_source.srt`、`subtitles_source.jsonl`。 |
|无 |`dubbing_config` |新增字段 |1.5 新增视频翻配配置能力：通过 `target_language` 指定目标语言，通过 `glossaries` 配置自动翻译配音的术语词或热词，通过 `custom_subtitle` 传入 UTF\-8 SRT 目标语言字幕，通过 `dialogue_enhancement` 配置人声增强档位。`custom_subtitle` 与 `glossaries` 不能同时传入。 |
|`watermark.aigc_watermark` |`watermark` |类型调整 |1.0 使用 `watermark.aigc_watermark` 字段控制显式水印。1.5 使用顶层 `watermark` 字段控制显式水印。 |
|`watermark.aigc_metadata` |无 |移除字段 |1.5 不再支持客户端自定义隐式水印元数据；隐式水印由平台统一处理。 |

**响应字段**

|Seed Audio 1.0 |Seed Audio 1.5 |变更类型 |概述 |
|---|---|---|---|
|`code`、`message` |`error` |结构调整 |* 1.0：使用顶层 `code` 和 `message` 返回错误信息。<br><br>* 1.5：使用 `error` 对象返回错误信息，成功时不返回该字段，并结合 HTTP 状态码表示请求结果。 |
|`audio` |无 |移除字段 |1.5 不再返回 Base64 音频；生成音频需通过 URL 下载。 |
|`url` |`content.audios[].url` |结构调整 |* 1.0：返回单个顶层音频 URL，有效期为 2 小时。<br><br>* 1.5：返回 `content.audios[]` 音频对象数组，音频分轨任务最多支持返回 6 条音轨；URL 有效期延长至 24 小时，最多下载 100 次。 |
|无 |`content.audios[].type` |新增字段 |1.5 音频分轨结果通过 `type` 标识音轨类型，包括 `speaker`（人声）、`sfx`（音效）、`bgm`（背景音乐）和 `composite`（复合轨）。 |
|无 |`content.audios[].description` |新增字段 |1.5 新增音轨说明回显，用于描述音频分轨场景下的音轨内容；复合轨通过该字段说明合并的音频类别。 |
|无 |`content.video_url` |新增字段 |1.5 新增视频地址返回能力，用于返回视频翻配或参考视频场景生成的视频。 |
|`subtitle` |`content.subtitles[]`、`content.subtitles_source[]` |结构调整 |* 1.0：返回内嵌字幕对象，包含 `text`、`sentences[]`、`sentences[].words[]` 及毫秒级时间戳。<br><br>* 1.5：返回字幕文件数组，支持 SRT 和 JSONL 格式。生成语言字幕通过 `content.subtitles[]` 返回，视频翻配的原文字幕通过 `content.subtitles_source[]` 返回。 |
|`duration` |`usage.final_duration_ms` |类型调整 |* 1.0：使用秒级 Float 返回处理后音频时长。<br><br>* 1.5：使用毫秒级 Integer 返回处理后音频时长。 |
|`original_duration` |`usage.duration_ms` |类型调整 |* 1.0：使用秒级 Float 返回原始音频时长，可用作计费用量依据。<br><br>* 1.5：使用毫秒级 Integer 返回原始音频时长，可用作计费用量依据。 |
|无 |`id`、`model`、`created` |新增字段 |1.5 新增请求 ID、实际模型版本和 Unix 秒级创建时间回显。 |
|无 |`output_format`、`audio_config`、`dubbing_config` |新增字段 |1.5 新增实际生效配置回显，包括输出格式、音频配置和视频翻配配置。 |

# 迁移检查清单

迁移前，建议按以下清单完成准入、改造和验收确认。

1. 已在 [火山方舟-开通管理页](https://ark.volcengine.com/region:cn-beijing/openManagement?LLM=%7B%7D&OpenTokenDrawer=false) 开通 Seed Audio 1.5 模型服务，并确认可用的 `doubao-seed-audio-1-5-261128` Model ID 或 Endpoint ID。

2. 已准备当前账号可用的 [API Key](https://ark.volcengine.com/region:cn-beijing/apiKey)。

3. 已确认目标账号的调用配额、并发、超时和重试策略能够支撑迁移后的业务流量。

4. 已完成业务能力映射，以及请求构造、响应解析、结果转存、用量统计、日志监控和异常处理改造；已为每个输入素材显式设置正确的 `content[].role`。字段差异参见 [字段映射表](https://ark.volcengine.com/region:cn-beijing/docs/migrate-from-seed-audio-1-0#migration-mapping)，完整字段说明参见 [音频生成 API](https://ark.volcengine.com/region:cn-beijing/docs/generate-audio-api)，更多调用示例参见 [Seed-Audio 1.5 教程](https://ark.volcengine.com/region:cn-beijing/docs/seed-audio-1-5)。

5. 已使用真实业务样本完成迁移回归验证，确认主流程、关键输入组合、附加产物、结果下载和异常处理符合业务预期。

6. 已确认迁移后的日志、监控、告警和请求追踪能力可用。

7. 已准备切换方案和回滚方案，并验证异常时可以恢复 Seed Audio 1.0 调用链路。

8. 在 Seed Audio 1.5 稳定运行前，已保留 Seed Audio 1.0 的调用配置和必要资源。

# 常见问题

**Seed Audio 1.0 何时停止服务？**

Seed Audio 1.0 的停止服务时间以官方公告为准。请根据业务需求在停止服务前及时完成模型迁移。

**Seed Audio 1.0 的资源包余额与配额是否可以迁移到 1.5？**

Seed Audio 1.0 和 Seed Audio 1.5 分属不同的付费体系。Seed Audio 1.0 的资源包余额、免费额度和限流配置不会自动迁移到 Seed Audio 1.5。
