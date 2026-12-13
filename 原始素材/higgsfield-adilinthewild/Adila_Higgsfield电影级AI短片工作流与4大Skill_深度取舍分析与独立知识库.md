# Adila × Higgsfield 电影级 AI 短片工作流与 4 大 Skill｜深度取舍分析与独立知识库

> **原文来源：** `@adilinthewildtempo` — *How to Make a Cinematic AI Short Film*
> - 中文页：`https://higgsfield.ai/zh/@adilinthewildtempo/blogs/make-a-cinematic-ai-short-film-with-higgsfield-the-workflow`
> - 英文权威原页：`https://higgsfield.ai/@adilinthewildtempo/blogs/make-a-cinematic-ai-short-film-with-higgsfield-the-workflow`（注：`/zh/` 页正文与提示词仍为英文，仅网页 UI 与部分参考标签中文化，故以英文原版为唯一权威底稿）
> - **成片案例：** 暗黑新黑色动作奇幻短片《ALLERGIC》（全片 36 条实产提示词、66.5 万字，视频段 100% 面向 **Seedance 2.5**，静图段分流 `GPT Image 2.5 / Seedream 5.0 Pro / Soul Cinema`）
> - **建库日期：** 2026-12-13
> - **隔离声明（严格遵守）：** 本文件及同目录原始归档为**完全独立知识库**，**未训练、未写入、未修改**你的现有导演主库（`.claude/skills/`、`工位/`、`启动.md`、`日志/` 均保持零变更）。待你审阅「第二部分｜深度取舍分析与候选收编清单」拍板后，再按需将选定模块定向吸收。
> - **与前次归档的边界：** 你仓库此前已归档同作者 `@adilinthewild` 的 [Blender + Higgsfield 五大案例实录](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/art-image/Higgsfield_Blender_Seedance25_五大案例与提示词架构实录.md)（主攻 **3D 白模预演支线**）；**本库为其完全独立的新作——“零 Blender 门槛的纯 AI 电影短片工业全链路 + 作者亲授 4 份真实 Claude Skill 源码 + 36 条全流程实产提示词”**，核心价值在**资产工程、表演/武指/剧作/光学 4 大 Skill 与 V2V 二次多机位重拍（Re-Coverage）**。

---

## 零、已完整下载的本地原始资产地图（零删节全量归档）

全部原始文件已保存在独立目录 `原始素材/higgsfield-adilinthewild/`，按需单点查阅：

| 资产类别 | 本地文件 / 目录 | 体积与内容清单 |
|---|---|---|
| **独立主文档（本文件）** | [Adila_Higgsfield电影级AI短片工作流与4大Skill_深度取舍分析与独立知识库.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/Adila_Higgsfield电影级AI短片工作流与4大Skill_深度取舍分析与独立知识库.md) | 全景拆解 + 对照 `short-drama-kb v5.3` 的逐项取舍裁决 + 独立可执行 6 大模块知识库 |
| **Skill 1 原包与源码** | [higgsfield-prompt-engine/SKILL.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/higgsfield-prompt-engine/SKILL.md)（原包在 `raw_packages/`） | 14.0 KB｜五要素剧作引擎（`Goal → Obstacle → Tactic → Reversal → Value Shift`）与三档 `What if` 审计/改稿协议 |
| **Skill 2 原包与源码** | [higgsfield-acting-skill/SKILL.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/higgsfield-acting-skill/SKILL.md)（原包在 `raw_packages/`） | 11.7 KB｜Tigran 表演导演体系（五阶表演阶梯、`ACTING TASK` 活眼任务块、镜像 `+/-` 核心轴对比配对） |
| **Skill 3 原包与源码** | [Anamorphic_skill.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/Anamorphic_skill.md)（原包在 `raw_packages/`） | 6.1 KB｜变形宽银幕物理光学锚定（焦段↔视频 FOV 换算、广角虚化四物理锚、散景/炫光实体化、9 项故障直修） |
| **Skill 4 原包与全量源码** | [higgsfield-fight-scene/SKILL.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/higgsfield-fight-scene/SKILL.md) 及同目录 `references/` | **56 份 Markdown（395 KB 解包）**｜截拳道 JKD × 咏春 Seedance 防穿帮武指引擎 v2.4（含 5 份核心技法卡 + 14 本李小龙/咏春原著拆解 + 35 个 YouTube 武术教程逐帧拆解） |
| **博客正文精排原稿** | [博客正文方法论_原文精排.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原文与36条提示词原稿/博客正文方法论_原文精排.md) | 26.1 KB｜原文全流程解说 + 4 份 Skill 原始 CloudFront 直链 + 全片 36 条提示词模型/画幅/分辨率/时长总索引 |
| **36 条实战提示词全量库** | [36条实战提示词全量库.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原文与36条提示词原稿/36条实战提示词全量库.md) | **690.5 KB（零删节 66.5 万字）**｜13 条静图提示词 + 23 条 Seedance 2.5 视频提示词完整逐字源码 |

---

# 第一部分｜全景架构拆解：作者到底是怎么拍出《ALLERGIC》的？

Adila 这套工作流的真正核心，**不是某一条魔法提示词**，而是一套把 **“Claude 多 Skill 导演大脑”** 与 **“Higgsfield 多模型资产管线 + Seedance 2.5 拍摄与二次多机位覆盖”** 咬合起来的**类实拍制片工业流**：

```mermaid
flowchart TD
    A["前期资产注册表<br/>Element Names 统一命名<br/>@char_* / @loc_* / @prop_*"] --> B["Stage 1：资产工场（13 条静图 + 3 条视频素）"]
    B --> B1["角色静图：GPT Image 2.5 双面板 / Soul Cinema JSON 三面板"]
    B1 --> B2["表面去AI味：Seedream 5.0 Pro 多图单职 Deslop 洗图"]
    B2 --> B3["【王牌】活体角色素：Seedance 2.5 + 真人自录声轨<br/>生成 @char_*_video_v1（锁脸+锁音色+锁动态）"]
    B --> B4["场景与群演：Anamorphic 空景板 → Seedream RELIGHT ONLY<br/>→ 180° 反打 → 10s 五视角静态探索视频 → 群演队列卡"]

    C["Claude 四大专业 Skill 大脑"] --> C1["prompt-engine<br/>剧作五要素审计"]
    C --> C2["acting-skill<br/>Tigran 活眼表演卡"]
    C --> C3["Anamorphic<br/>物理光学与FOV"]
    C --> C4["fight-scene v2.4<br/>JKD/咏春纯正向几何"]

    B3 --> D["Stage 2：Seedance 2.5 场景拍摄（20 条主戏提示词）"]
    B4 --> D
    C1 & C2 & C3 & C4 --> D

    D --> D1["常规/对话戏：一词多抽 2~6 条 30s → 剪辑台拼装精华片段"]
    D --> D2["高难动作戏：高位站位图 @Image 1 → 30s 基础近景暴击版（Prompt #33）"]
    D2 --> D3["【王牌】V2V RE-COVERAGE（Prompt #34）<br/>锁动作时机、全换 7 组荷兰角穿物中全景常速重拍"]
    D2 --> D4["Forward Extend（Prompt #35）<br/>从真实尾帧续拍 10s 一镜到底绝杀收尾"]
    D1 & D3 & D4 --> E["后期非编混剪成片"]
```

### 全片 36 条提示词的实产真相（关键量化数据）
- **模型分工极清晰：**
  - `GPT Image 2.5`（#01–#02）：真人写真转双面板角色设定（左 50mm 全身 + 右 85mm 特写，6,000 字级精细解剖）。
  - `Seedream 5.0 Pro`（#03, #26, #29）：专干三件外科活——**多材质 Deslop 洗图（仅 510 字符）**、**纯重打光 `RELIGHT ONLY`（3,281 字符）**、**JSON 宏观道具证据图（4,122 字符）**。
  - `Soul Cinema`（#04, #08–#10, #20–#21, #25, #27）：专出 **Anamorphic 2.39:1 电影质感空景板、180° 反打墙面、三面板反派角色与 5 人黑帮群演队列卡**。
  - `Seedance 2.5`（#05–#07, #11–#19, #22–#24, #28, #30–#36，共 **23 条**）：从 550 字符的 **Video Character Element**，到 1.1 万字符的空房五视角/延长续拍，再到 4–5.7 万字符的 30 秒高密多镜/一镜到底重场戏。
- **反直觉真相（拆穿神话）：**
  - 作者的 30 秒重场戏提示词动辄 **40,000–57,275 字符**（如 Scene 4A 对话 51K、Scene 4B.2 变身 57K、Scene 4C.1 基础打斗 51K），**但即便写到 5 万字，依然无法一条 30 秒直接交付！**
  - 原文坦承：Scene 1.1 电话戏用了 **4 条 30s 取不同段拼接**；Scene 3.2 走廊打斗用了 **2 条 30s 借甩镜模糊隐藏接缝**；Scene 4A 办公室对话更是用了 **6 条 30s 各取 3–6 秒拼装**！这直接印证了一个硬规律——**30s 多镜单条不是一镜定终身的许愿池，而是“单条批量生成多个可选镜头素材”的拍摄场**。

---

# 第二部分｜深度取舍分析（对照你的 `short-drama-kb v5.3` 逐项裁决）

> **评审立场（不吹不黑，直给导演级判断）：**
> 你的 `short-drama-kb v5.3` 在**中文短剧节奏、高燃 3A CG/仙侠打斗（`v16`）、情绪克制/爆发双轨、三轨物理隔离、防抽卡程序化门禁（三联脚本）与 3D 白模支线**上已经高度成熟；而 Adila 这套体系的真正杀伤力集中在**“电影级实拍制片工程（前期动态角色素 + 后期 V2V 二次多机位覆盖）”、“表演心理引擎的深度结构化”、“剧作反转-改判验毒法”和“写实功夫去术语防先验坍缩”**。
> 下面逐一拆开**取什么、改什么、隔离什么、舍弃什么**。

## 一、六大模块逐项对照裁决总表

| 模块 | Adila 原版核心 | 你现有 `short-drama-kb v5.3` 现状 | 裁决结论 | 核心理由（直指痛点） |
|---|---|---|---|---|
| **1. 资产工业化流水线（Stage 1）** | ① **Video Character Element**（静图+自录声轨→活体视频素）；② **Seedream 5.0 多图单职 Deslop 洗图**；③ **`RELIGHT ONLY` 纯重打光**；④ **10s 5 视角静态空房探索视频**；⑤ 统一 `@` 资产命名注册表；⑥ 群演同服队列卡 | 有三视图/四宫格/隐形模特/刷环境光/三段洗图，但**尚无“静图+真人声轨→动态视频角色素”标准 SOP**，也缺“纯重打光锁几何模板”和“空房 5 视角静态探索视频→截高位俯拍图”工程 | **【强烈吸收 · 净增量王牌】** | **Video Character Element** 是连载短剧/电影短片锁脸+锁音色+锁动态微表情的终极解法（直接升级你的参考资产轨）；**空房 5 视角探索视频**零成本解决多机位空间一致性与高位俯拍底图来源！ |
| **2. `higgsfield-prompt-engine`（五要素剧作引擎）** | 定制五要素（`Goal / Obstacle / Tactic / Reversal / Value Shift`）；核心死规：**不改判观众对人物评价的反转＝死反转（INERT）**；输出固定 `AUDIT` 诊断 + 三档 `What if`（最小修补/彻底重写/可选） | `script-shanyin`（山音五阶段）极强于**创意先行、微缩试奏、反庸俗、体验与余味、20 部电影满血解剖**，但阶段 3b/5 偏宏观结构体检，缺少针对**单场/单序列“策略信息增量 + 反转改判观众 verdict”**的微观手术刀 | **【局部吸收 · 做外挂不替代】** | **绝不能用它取代山音做前段选题/创意**（否则变成机械逻辑题，杀掉余味与讲法自由）；但**完美契合作为山音阶段 3b/5「剧本医生」的“强冲突/惊悚序列反转验毒外挂”**，尤其是“死反转（INERT）捕手”和“失败策略必须返回新信息”两刀极毒极准！ |
| **3. `higgsfield-acting-skill`（Tigran 表演调度）** | 五阶表演阶梯（`结局反推事件 → 全员同事件镜像 → 表面物理行为作通道 → 共享无声方向 + 不同动机燃料 → 个人目标 → 障碍 → 逐句对人动词与眼部核查`）+ **镜像 `+/-` 核心轴对比配对** + 活眼安全句 | `perf-restrained` 第 10 技已有《Anerneq》同源的 `目标→障碍→策略` 4 行摘要与情绪五拍；但**缺少“全员共享隐形方向 + 不同燃料”、“以结局反推全员镜像事件”、“物理行为作通道”与“镜像 `+/-` 核心轴双人配对”**四把高阶导演钥匙 | **【深度融合 · 分层落地】** | 对真人写实情绪戏/对峙戏是**质的升维**！但必须做**分层隔离改造**：把 Tigran 的心理目标/动机放在【导演设计层/独立表演任务块】，**绝不违反你 `exec-seedance25` 的台词前缀铁律**（台词 `{}` 前依然只写纯声学执行），避免中文 Seedance 照字面硬演！ |
| **4. `Anamorphic_skill.md`（变形宽银幕光学）** | 零品牌纯视觉证据；焦段→**视频对角线 FOV 角度**；**广角强虚化物理四锚**（焦点+1–3m+全开+融化层）；竖椭圆散景＋**光源色温匹配水平炫光**；无品牌胶片（`500-speed tungsten`）；9 项翻车直修表 | `art-image` 第 8 节与 `cam-shot` 已有 8 组经典器材双写公式与对角 FOV 概念，但**缺少“广角虚化物理四锚”**、**“暖光源禁用蓝拉丝改暖橙拉丝”**细节，且默认点名品牌（ARRI/Panavision/Kodak） | **【精准补丁 · 双轨共存】** | 保留你原有的“器材名+视觉结果双写”（日常更省字且审美唤醒强）；精准吸收其 **4 项外科补丁**：① 广角强虚化物理四锚；② 炫光色温必须匹配实景光源（防暖灯出假蓝拉丝）；③ 遇品牌 Logo 污染时切入无品牌底片/光学写法；④ 9 项光学翻车直修速查表！ |
| **5. `higgsfield-fight-scene` v2.4（JKD × 咏春 56 文件）** | 56 份武术资产；**`v1.4` 去武术术语＋纯正向几何锁**；**`v1.5` 非常规招式三层防先验坍缩锚**（日常类比+显式接触面+矢量一致反应）；**`v2.0` 臃肿五阶段引擎回滚实证**；JKD 碎节奏截击 vs 咏春中线粘手 | `fight-combat`（史诗打斗 v16）统治 **3A CG / 仙侠 / 超能力 / 雾山国漫 / 巨物战**（0 秒起打、高速切镜、粒子永驻、毁地断柱）；传统武学库偏中式兵器/柔道/擒拿，缺**现代写实近身截击（JKD）与中线粘手（咏春）**专项，也缺**非常规动作防先验坍缩三锚** | **【严守赛道隔离 · 吸收 3 大底层法则】** | **绝不把 JKD“打完站着静止 1 秒”混进你的 3A 仙侠 v16！** 写实街头/功夫动作单独成支；但务必提炼吸收其 **3 大全赛道通用实测法则**：① 非常规动作三层防先验坍缩法（极治“反手拳变直拳”类模型误解）；② 去专业术语＋纯正向几何锁；③ 警惕过度拆解臃肿节拍导致模型丢失核心事实（`v2.0` 教训）！ |
| **6. Stage 2 提示词工程与后期覆盖（36 条 66.5 万字）** | ① **V2V `RE-COVERAGE` 二次多机位重拍（Prompt #34）**；② **2D 高位平面站位图 `@Image 1`（Prompt #32+#33）**；③ **前景身体遮挡藏变身（4B.2）**；④ **台词霸权律（`if timing drifts, the words win`）**；⑤ **`Forward Extend` 续拍**；⑥ **4–5.7 万字超长 30s 强冗余英文提示词** | 有 10–15s 黄金分片、首句影视对标、中文 1500–4500 字高密控骨、红圈落点图、白模二次 V2V、三联程序硬门禁；**缺“实拍成片→V2V 多机位 Re-Coverage 双机混剪”与“2D 平面站位图”SOP** | **【王牌强吸收 ＋ 坚决舍弃 5 万字注水】** | **V2V `RE-COVERAGE`（Prompt #34）是全篇最炸裂的工业级大招**——一条实拍打斗成片直接反生 7 组荷兰角穿物中全景，实现 AI 电影“真多机位双轨混剪”！同时**坚决舍弃“单条 30s 塞 21 镜 + 5 万字符六处重复注水”**，坚持你库内 **10–15s 分片 × 中文高密表达** 的积分性价比优势！ |

---

## 二、四大深层冲突与反常识实测警示（避免盲目照搬踩大坑）

### 冲突 1｜为什么 Adila 的 30s 提示词写到 4–5.7 万字符？我们该跟吗？
**实测解剖真相：** 我们用脚本统计了 Prompt #19（40K）、#22（42K）、#28（51K）、#30（54K）、#33（51K）的内部区块占比，发现篇幅爆炸的真正原因有三个：
1. **单条贪心塞入 15–21 镜（30 秒）**：比如 Prompt #19 在 30 秒里塞了 21 个镜头，Prompt #33 塞了 15 镜 14 次硬切＋15 次变速点，每个镜头都要完整交代机位、景别、光影、位置与反应。
2. **极度重度冗余复述（Law of Redundancy）**：同一件事实（如“Adam 穿黑皮大衣、不碰电棍、每 3 秒频闪”）在 `SCENE CONTEXT`、`ACTIVE REFERENCES`、`CAMERA`、`ACTION TIMING`、`POSITIVE CONSTRAINTS / HOLD FOR THE FULL TIMELINE` 中被换着花样重复写 **4–6 遍**（仅 Prompt #33 尾部的 `HOLD FOR THE FULL TIMELINE` 就占了 5,075 字符，占全文 10%！）。
3. **英文单字符信息密度低**：50,000 英文字符约等于 8,500 英文词，换成高密度中文大约对应 10,000–13,000 汉字，已经超过 Seedance 2.5 中文单条注意力衰减临界点（你库实测中文黄金区为 **1,500–4,500 字，复杂长段 ≤8,000 字**）。
4. **成本真相**：即便写到 51,296 字符，作者在 Scene 4A 依然抽了 **6 条 30 秒**才剪出一段完整对话！
- **取舍结论：** **【坚决舍弃 5 万字超长冗余体】**。保留它的**三大高价值结构块**（① `ACTIVE REFERENCES` 写死“继承什么 + 严禁继承什么”；② `DIALOGUE — VERBATIM AND COMPLETE` 台词霸权律；③ 精炼版 `全程物理/状态不可逆锁`），但长度死守你的 **10–15 秒分片 × 1500–4500 中文字符** 黄金甜区！

### 冲突 2｜`higgsfield-fight-scene v2.0` 的血泪回滚 vs 你的 `史诗打斗 v16`
- 在 `higgsfield-fight-scene/SKILL.md` 的版本注释中，作者写下了一句极其珍贵的实测教训：
  > `v2.0: ROLLBACK of v1.8 — combat-impact-director (a Gemini synthesis) worsened generations. Its five-phase engine bloated the beats; the working rule is that bloated prompts cause critical facts to be lost.`
- 并且 `v2.4` 还将所有动漫冲击帧（`X1–X9`）从写实格斗 Skill 里彻底剥离到独立 Skill 中。
- **这对你的重大提醒：**
  - 你的 `史诗打斗 v16` 在 **3A CG / 仙侠 / 超能力** 赛道（强特效、大位移、环境破坏）经过实测有效；但如果拍**写实近身格斗（徒手/街头/拳脚/咏春/截拳道）**，绝对不要硬套五阶段拆解和满屏粒子残影，必须切换回**极简、干净、纯物理几何＋一招一反应**的写实格斗逻辑！**“写实格斗”与“超能史诗打斗”必须物理分流！**

### 冲突 3｜“零品牌纯视觉证据” vs “机身/镜头型号＋视觉结果双写”
- `Anamorphic_skill.md` 严禁在提示词里出现任何品牌或厂商名（如 ARRI、Panavision、Kodak），理由是**一旦写品牌名，图像/视频模型有时会把品牌 Logo 印进画面**，且模型真正服从的是视觉证据而非标签。
- 你现有的 `art-image` 与 `cam-shot` 采用**“型号＋视觉结果双写”**（如 `成像参考 Panavision C-Series 50mm T2.0 变形宽银幕，表现为竖椭圆散景与水平拉丝炫光`）。
- **取舍结论：** 日常创作保留你的**双写公式**（对 GPT Image / 即梦 / Seedance 唤醒高阶电影色域先验更快）；但将 Adila 的**无品牌光学物理写法**列为**高危排雷替换方案**——凡发现成片莫名冒出相机/胶片 Logo、画面发假、广角不虚化或暖灯强出假蓝拉丝时，立刻切用 `Anamorphic_skill` 的纯视觉证据句式！

### 冲突 4｜`ACTING TASK` 心理动机写进视频提示词 vs 台词前禁写心理动机
- 你现有 `exec-seedance25` 有一条实测铁律：台词前写“怎么说”时**只写声学状态（音量/语速/气口/停顿），严禁写心理动机或潜台词**，防止模型照字面硬演或把注解念出字幕。
- 而 Adila 的 `higgsfield-acting-skill` 在视频提示词中单开一个 **`ACTING TASK`** 独立区块，把 `SCENE DIRECTION / MOTIVE / GOAL / OBSTACLE / TACTIC` 全写进去，**并且核心秘诀在于 `TACTIC` 与 `Moment to moment` 全程翻译成了可拍摄的“眼神核查动词”**（如“盯着对方双眼寻找一丝信任的火花”、“偷瞄对方再在被抓包前弹回袜子”），同时明确**禁止任何情绪形容词（sadly / nervously）和面部编舞（brows lift）**！
- **取舍结论：** 两者本质**并不矛盾，而是互补的两层**！
  - **台词 `{}` 前缀**：死守你现有的**纯声学执行规范**（不写心理动机）；
  - **独立 `【表演任务】` 块（重场情绪/对峙文戏按需启用）**：吸收 Tigran 的完整五阶逻辑，确保每个角色（含沉默听众！）的眼睛里都有**对对手执行的实时动词任务**，彻底告别玻璃死眼！

---

## 三、未来收编进你导演主库的【候选优先级清单】（等你拍板后再执行）

> 当前全部留在本独立库内，**零改动主库**。等你审完后，只需报编号（例如：“把 P0-1、P0-2、P1-1 收编进主库”），我再按 `维护手册.md` 规范精准融合并跑全套测试。

| 优先级 | 候选编号 | 拟吸收模块 | 建议落点（若批准） | 预期收益 |
|---|---|---|---|---|
| **P0（最强王牌）** | **P0-1** | **V2V 二次多机位覆盖（`RE-COVERAGE`）工作流** | `exec-seedance25/references/` + `工位/动作导演.md` & `工位/导演.md` | 用 1 条实拍成片反生 7 组荷兰角穿物中全景，打通 AI 短片“真多机位双轨混剪” |
| **P0（最强王牌）** | **P0-2** | **动态视频角色素（Video Character Element）＋ Seedream 多材质 Deslop 洗图 ＋ `RELIGHT ONLY` 纯重打光 ＋ 空房 5 视角探索视频** | `art-image/references/生图提示词手册.md`（资产工程节）+ `exec-seedance25` | 彻底升级连载项目“跨全片锁脸+锁原声+锁空房多机位”工业标准 |
| **P0（最强王牌）** | **P0-3** | **2D 高位平面站位图注入合同（Blocking Diagram `@Image 1`）** | `exec-seedance25/SKILL.md`（与现有红圈落点法并列升级） | 零 Blender 门槛锁死复杂打斗/群戏 0 秒起始站位与朝向，且不锁死镜头机位 |
| **P1（高价值升维）** | **P1-1** | **Tigran 五阶表演梯子（1a 结局反推事件 / 1b 全员镜像 / 1c 物理通道）＋ 镜像 `+/-` 核心轴配对法** | `perf-restrained/SKILL.md`（升级第 10 技） | 把现有 4 行 Anerneq 摘要升维成可完整落地的主角/听众双活眼系统 |
| **P1（高价值升维）** | **P1-2** | **五要素剧作“死反转（INERT）审计外挂” ＋ 三档 `What if` 改稿协议** | `script-shanyin/references/core/04-stage5.md`（阶段 5 剧本医生可选外挂） | 精准捕杀“情节翻了但观众对人物看法没变”的假反转，以及“失败不返信息”的灌水戏 |
| **P1（高价值升维）** | **P1-3** | **非常规动作三层防先验坍缩锚（日常视觉类比＋接触面＋矢量一致反应）＋ 截拳道/咏春写实近战风格支线** | `fight-combat/references/动作语言.md` & `武学流派与兵器招式库.md`（严格与 v16 超能线隔离） | 根治反手拳/侧踹/擒拿被 AI 坍缩成普通直拳或古装广播体操的顽疾 |
| **P2（精准外科补丁）** | **P2-1** | **变形宽银幕广角虚化物理四锚 ＋ 炫光色温匹配实景光源 ＋ 9 项光学翻车直修表** | `art-image/references/生图提示词手册.md` + `cam-shot/references/情境化全局影调与器材美学库.md` | 解决广角全片死锐、暖灯冒出假蓝拉丝炫光、模型误印品牌 Logo |
| **P2（精准外科补丁）** | **P2-2** | **前景身体遮挡藏变身法（In-Camera Occlusion Morph）＋ 台词霸权律（`if timing drifts, the words win`）** | `exec-seedance25/SKILL.md`（高阶工程技法） | 低成本稳定实现真人→怪物/换装无缝变身，防止多镜对话切镜吞字 |
| **永不合入（坚决舍弃）** | **DROP-1** | **单条 30s 塞 15–21 镜的 4–5.7 万字英文重度冗余写法** | **不合入** | 边际收益递减、依然要抽 4–6 条拼剪、严重浪费 Seedance 积分且不适配中文高密度表达 |
| **永不合入（坚决舍弃）** | **DROP-2** | **用 `higgsfield-prompt-engine` 替代山音做前段创意 / 把 JKD 静停节拍混入 3A 仙侠 `v16`** | **不合入** | 破坏既有创意余味与高燃超能动作张力（严防四不像） |

---

# 第三部分｜独立完整实战知识库（Adila × Higgsfield Standalone KB）

> **使用方式：** 未来只需读取本文件第三部分（KB-01 至 KB-06），即可独立按 Adila 的完整电影级短片工业流执行创作，无需改动或加载现有导演主库。需要查阅逐字英文原版提示词或 56 份武术子库时，按各节指针单点直读同目录源码。

---

## KB-01｜Stage 1：电影级资产工业化流水线（Asset Engineering SOP）

### 1. 全局资产命名注册表（Element Names Registry）
在 Claude 写作与 Higgsfield/Seedance 挂载之间**强制使用同一套可读命名规范**，彻底杜绝 `@图1/@图2` 跨场错乱：
- **核心活体角色（视频素）：** `@char_<角色名>_video_v1`（如 `@char_adam_video_v1`）
- **角色特殊形态/局部特效（静图素）：** `@char_<角色名>_<形态/伤痕>_image_v1`（如 `@char_victor_werewolf_image_v1`、`@char_victor_wound_image_v1`）
- **配角/群演队列：** `@char_<场景>_<角色>_image_v1`（如 `@char_corridor_guards_image_v1`）
- **固定场景双侧墙面：** `@loc_<空间>_<朝向/地标>_v1`（如 `@loc_room_victor_sofa_v1` 与 `@loc_room_victor_door_v1` 成对建档）
- **核心连续道具：** `@prop_<道具名>`（如 `@prop_adam_pistol`、`@prop_spent_bullet`）
- **单场临时直传输入：** `@image_1 … @image_5`、`@video_1`（仅限当前提示词按序挂载）

### 2. 人物设定双轨生成法
- **轨道 A｜真人照片转双面板设定图（`GPT Image 2.5`，参考 Prompt #01/#02）：**
  - 结构：**左半幅 50mm 胸高全身正立（头身比 1:8）＋ 右半幅 85mm 眼平头肩特写（瞳孔高光、疤痕、胡茬、配饰全清）**，统一无缝冷浅灰影棚底＋同方向前左硬主光。
  - **显式身份剥离声明：** 写清原照片只锁骨相/脸型/五官比例/痣的位置，肤色/发色/身高/体型按正文重构（`the reference man's dark hair and skin tone do not appear in the result`）。
  - **显式色比公式：** 句尾用百分比锁死视觉权重（例：`Palette of 70% black leather and washed-black cotton, 18% cool neutral grey backdrop, 12% pale white skin, white hair, the white belt and polished silver`）。
- **轨道 B｜JSON 结构化三面板设定图与宏观证据道具（`Soul Cinema / Seedream 5.0 Pro`，参考 Prompt #04/#29）：**
  - 版式：`LEFT 正面全身` + `CENTER 背面全身（等比）` + `RIGHT 正脸大特写`；
  - 字段骨架：`Caption` / `STYLE` / `COMPOSITION` / `SCENE` / `CINEMATOGRAPHY_AND_LIGHTING` / `CAMERA_AND_LENS` / `PHYSICAL_ATTRIBUTES` / `HEX VALUES`（注意：JSON 与 HEX 色值**仅用于静态生图阶段**，严禁带入 Seedance 2.5 视频提示词！）。

### 3. “Deslop”多材质独立注入洗图法（`Seedream 5.0 Pro`，参考 Prompt #03）
当基础人设图结构已对但表面带“AI 塑料/磨皮味”时，**不要重写长提示词**，改用 **1 图 1 职责（One Reference, One Job）** 精准换材质：
- 挂载顺序：`@image_1` 核准人设底图 ＋ `@image_2` 发丝实拍材质 ＋ `@image_3` 真实皮肤微肌理 ＋ `@image_4` 背景质感 ＋ `@image_5` 黑色棉质 T 恤织物纹理。
- 极简外科指令模板（510 字符）：
  > `On the RIGHT panel, make a highly detailed half-body portrait photo of this character — show the skin and hair in fine detail. Take the hair texture from @Image 2 and adapt it onto this character in @Image 1. Take the skin texture details from @Image 3 and adapt them to this character... Use @Image 5 as the texture for the black t-shirt. On the LEFT panel, add a full-length photo of the character - keep it the same.`

### 4. 【核心王牌】活体视频角色素（Video Character Element · Seedance 2.5，参考 Prompt #05–#07）
**痛点：** 仅挂静态人设图拍整部电影，不同场次的动态五官比例、下颌运动与说话音色极易漂移。
**解法：** 先把核准后的静图 + 真人预先录制的干声（作者自录男主声音、找朋友录配角声音）喂入 Seedance 2.5，生成一条 **5–10 秒中性棚拍动态表演参考视频**并保存为 `@char_*_video_v1`：
- **标准模板：**
  > `Animate the attached approved [NAME] character image into a short video reference. Preserve his exact face, [hair/eyes/build/wardrobe]. Show a clear three-quarter face view, a small natural head turn, a blink, a quiet breath and restrained jaw movement [plus 1 signature micro-shift: e.g., restrained knowing smile → brief shift to irritation]. Use the attached authorized voice recording for his vocal performance; keep the face clearly readable. Neutral studio background, stable light, no camera orbit, no outfit changes, no music or on-screen text. Save the approved result as @char_[name]_video_v1.`
- **后续在全片调用时的外科合同：**
  > `@char_ron_video_v1 — VIDEO ELEMENT — RON. Face, grey hair, hands, and wardrobe match the reference. VOICE: use the voice heard in this reference—the same timbre, low rough register, rasp, and breath—through every line, from nervous speech to the full scream. The reference controls identity and voice; pose, props, and lighting come from this prompt.`

### 5. 场景空间工程四连招（从单图到可拍摄立体片场）
1. **无人物空景主板（`Soul Cinema` + `Anamorphic_skill`，Prompt #08–#10, #20, #25）：** 固定 3/4 对角机位、空房间零人物零倒影、写清地面/墙面/实用光源位置。
2. **纯重打光洗夜（`Seedream 5.0 Pro · RELIGHT ONLY`，Prompt #26）：**
   - 当初版空房构图绝佳但昼夜/光比不对，**严禁重抽！** 首句强锁：
   > `RELIGHT ONLY. Keep this exact frame: same camera position, same wide 2.39:1 composition, same lens, same furniture, paintings, curtains, walls, rug... nothing moves, nothing is added or removed. Change only the lighting.`
   - 再逐盏点亮室内实用灯（壁灯 2700K、画框射灯、边桌台灯、酒杯暖反光），明确**欠曝 2/3 档但抬起暗部黑位（underexposed by 2/3 stop, lifted shadows, nothing crushes to pure black）**。
3. **180° 对立墙面反打板（`Soul Cinema`，Prompt #27）：** 为同一间房生成对立面（沙发墙 `@loc_room_victor_sofa_v1` ↔ 门墙 `@loc_room_victor_door_v1`），严格继承木护墙板、壁灯、地板与色温，确保对白正反打穿帮为零。
4. **【工程奇技】10 秒 5 视角静态空房探索视频（`Seedance 2.5`，Prompt #32）：**
   - 把正反两面空房参考图喂入 Seedance 2.5，生成一条 **10 秒、5 段、每 2 秒硬切、绝对静止三脚架（`ABSOLUTELY STATIC, zero camera move, zero people, zero smoke`）** 的同房五视角视频（含全景、中景、**高位俯瞰视角**）——既验证空间三维自洽，又直接截出**高位俯拍帧**作为后续打斗的 2D 站位底图！

### 6. 群演同服队列参考卡（Group Lineup Reference，Prompt #21）
需要 3–5 名同帮派/同工种打手且在打斗中**每个人都不能串脸**时：
- 单张 `16:9` 无缝浅灰底、**严禁分格线/编号文字**、50mm 胸高平拍全身（脚底齐平无裁切无重叠）；
- 统一着装规范（如全黑夹克/黑裤/黑靴），**从左到右按 1–5 依次锁死差异锚**：体型（最高/最宽/拳击手型）、脸型、发型、领口开合、纹身部位与手持单道具；进视频时直接按 `GUARD 1 (1st on the sheet) ... GUARD 5 (5th)` 逐一绑定命运与招式！

---

## KB-02｜五要素剧作审计与写作手册（`higgsfield-prompt-engine` 精编）

> 原始全文：[higgsfield-prompt-engine/SKILL.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/higgsfield-prompt-engine/SKILL.md)
> **铁律：** 以下五要素是作者的**非教科书定制定义**，审计与写戏时严禁用泛泛教材概念替换。

### 1. 五要素硬因果链（Spine）
```
Goal（不可变总目标）
  → Obstacle（真危及性障碍，标注局部/全局尺度）
    → Tactic（受威胁逼出的合理探测；失败必返回新信息）
      → Reversal（预期逆转：行动反噬 / 隐藏主体揭晓，每序列 ≥1 次）
        → Value Shift（观众对人物评价的动态改判；无改判＝死反转 INERT！）
```

| 要素 | 定制死定义 | 必过审计测试（不通过即判死） |
|---|---|---|
| **1. Goal（目标）** | 主角为解决“已建立之既成事实”（可以是远史，也可以是上一分钟刚沾上的臭味）而拼命尽快达成结果的**唯一不变主目标**。主角可以选错**策略**，但绝不弄错目标。 | **删场测试（Removal Test）：** 把这场戏抽掉，通往全片总目标的因果链还断不断？不断＝孤儿场，必删或重写！ |
| **2. Obstacle（障碍）** | **危及**某一阶段或整个目标成败的强硬处境——它不只是“增加代价”，而是制造**真实的失败风险（Jeopardy）**。形态分“分支搜索空间”（如查海量文件夹+限时）或“单一硬墙”（如电脑没电→派生买充电器子序列）。 | **风险与尺度测试：** 明确说出“什么正在面临失败风险”以及尺度是**局部（Stage）**还是**全局（Whole Goal）**。没有真实风险＝假障碍，戏必松垮。 |
| **3. Tactic（策略）** | 风险逼迫主角基于**当前不完整认知**做出的合理押注——这是**不确定性下的搜索（Search under uncertainty）**，不是主角犯蠢。戏剧张力来自**认知/真相落差（Knowledge/Truth Gap）**。 | **信息返回测试：** 一次失败的策略只有在**返回新信息、缩小搜索空间、重塑下一步行动**时才成立；如果失败后主角一无所获、原地打转（Wheel-spin）或根本没理由试，判弱！ |
| **4. Reversal（反转）** | 与策略预期完全背道而驰的局势翻转。两大王牌形态：① **自我行动反噬（My own action flips on me）**（为体面去洗澡→反而迟到错过提案）；② **隐藏主体揭晓（Hidden agency revealed）**（以为自己在摆弄的人/物其实一直在暗算或暗助自己，常在真相落差闭合瞬引爆）。 | **序列密度测试：** 单个场次可以纯升级，但**每一个闭合序列（从某个危机打开到解决/迫使换路）内必须 ≥1 次反转**；嵌套子序列同样各自需要反转。 |
| **5. Value Shift（价值改判）** | **【核心基石】由反转触发的、发生在观众脑海中的“对人物评价的重新审判”**（不在纸面上，在观众心里！）。例：老好人 → 老练 → 狡猾 → 原来已走投无路 → 孝子 → 妈宝 → 这才是真男人。 | **死反转捕手（INERT Test）：** 每个反转必须能明确写出观众的 **`改判前评价（before-verdict）→ 改判后评价（after-verdict）`**！写不出来＝**死反转（INERT）**，无论情节翻得多热闹都是废铁！且跨序列的改判轨迹必须是**纵深递进弧线**，而非无意义左右横跳。 |

### 2. 三模式与三档 `What if` 改稿协议
- **AUDIT（审计）**：按 5 要素逐条过链 → 锁定**唯一最弱点（WEAKEST POINT）** → 给出 **三档 `What if`**：
  1. **#1 Minimal（最小外科修补）**：从原稿出发，**只改最弱那一环**，保留作者其余全部设定；
  2. **#2 Clean（彻底重构版）**：即使偏离原稿较多，也给出一套五要素全闭环的满血方案；
  3. **#3 Optional（可选增味版）**：仅当确实带来额外价值时才提供，绝不硬凑。
- **WRITE / CO-WRITE**：动笔前先明列全部 5 要素，直接交付标准剧本格式（Final Draft 格式）；多方案选项必须差异在**策略与/或反转（从而产生不同的 Value Shift）**，而非仅仅换语气。

---

## KB-03｜Tigran 表演调度与活眼实战手册（`higgsfield-acting-skill` 精编）

> 原始全文：[higgsfield-acting-skill/SKILL.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/higgsfield-acting-skill/SKILL.md)
> **核心铁律：** 演员“活起来”的原因，是**脸后面的大脑正在真实地忙着执行策略**。**绝不靠打眼神光去救死眼，靠给眼睛派任务救死眼！** 严禁写情绪形容词（`sadly / nervously`），严禁写外部五官编舞（`brows lift / mouth trembles`）。

### 1. 五阶表演导演阶梯（必须严格按序推导）
- **Step 0｜先通读全场全部对白：** 绝不针对单句写表演任务；任务贯穿整场交锋（哪里撑住、哪里崩裂）。
- **Step 1｜全场唯一共享的“无声方向”（`SCENE DIRECTION`）：**
  - 所有角色共同朝向的隐形默契（例：母亲送儿参军打包行李——两人共同的无声方向是“**别弄疼对方、保持积极、绝不留悲伤**”）。**注意：** 场方向绝不是电影的主题或剧作揭秘——角色从不演“电影的意图”。
  - **法则 1a｜用结局反推事件命名（The ENDING names the event）：** 先看最后一句/最后一拍（尤指表面说别人、实则说自己的双关尾句），倒推整场的真正事件。
  - **法则 1b｜全员同在单一事件中互为镜像（ALL in one event）：** 包括沉默听众甚至昏迷者！如果某个在场人物游离在事件之外，说明事件定错了。
  - **法则 1c｜表面物理行为是承载通道（The PHYSICAL ACTION is the channel）：** 日常事务（如“例行查房”“整理行李”）保留为镜头可拍的表面地形，**每个角色必须拥有各自独特的可见物理通道**来推进同一核心事件（如查房事件“寻求自我宽恕”：病人通过闭眼回忆落泪、老医生通过一丝不苟写数据维护医生尊严、年轻医护通过超出清单的照料赎罪）。
- **Step 2｜各异动机燃料（`MOTIVE` — Same Direction, Different Fuel）：** 同一共享方向，各自背后燃料不同（儿子硬撑是为了妈妈；妈妈硬撑是因为迷信“临行落泪不吉利”）。动机必须服从既成处境（已同流合污者不能演道德白莲花）。
- **Step 3｜个人私密目标（`GOAL`）：** 从动机长出的普通、可演的私密战斗，不与场方向同词。
- **Step 4｜压迫防线的障碍（`OBSTACLE`）：** 随时可能冲垮共享方向的真实情绪/残酷事实。**铁律：没人去演这个障碍/情绪，所有人都在拼命挡住它不漏出来——观众正是透过这道防线的压力感受到情绪，甚至因此落泪！**
- **Step 5｜逐句对人动词与眼部任务（`TACTIC` + `Moment to moment`）：**
  - 写清角色正在**对对手做什么动词**，以及**眼睛正在核查什么**：
    - `checking both of the partner's eyes for a sparkle of trust`（在对方双眼间扫视寻找信任的火花）
    - `registering after each point: did it land? interested or about to smirk?`（每说完一点立刻核查：打进去了吗？是在听还是准备嘲笑？）
    - `stealing looks and snapping back before being caught`（偷瞄一眼，在对方抬头前瞬间弹回手上物件）
    - `watching her hands, not her face — because her face is where the danger is`（只盯她的手不看她的脸——因为看脸就会破防）
  - 精确标出“燃料耗尽、防线开裂”的那一句台词（裂口本身就是全场演技核爆点）。
  - **沉默听者同样必须领任务：** 如“判断他是不是认真的”“等他抖包袱”“维持表面气氛”。

### 2. 镜像 `+/-` 核心轴双人对比配对法（Contrast Pairing）
两人对手戏要高级，给双方设计**镜像反转的一正一负（`+ / -`）**，并钉死**唯一本质轴（ESSENTIAL AXIS）**：
- 经典样板（实验室老医生 vs 年轻医护，本质轴 = **对病人的关怀**）：
  - **老医生**：对公司忠诚（`+`） / 对病人冷漠（`-`）→ 表面“冷漠”其实是失去希望后的结痂，他在暗中测试年轻人能否守住良知；
  - **年轻医护**：已拿钱妥协（`-`） / 对病人关怀（`+`）→ 他的“例行公事”是盔甲，且终将裂开。
- 两人表面都在推同一方向（“走例行公事”），但底层的 `+/-` 镜像差异会通过眼神和手部通道自然渗出。

### 3. Seedance 提示词标准块模板（含活眼防呆安全句）
```text
ACTING TASK — [角色名] (he is fully invested in his tactic; the work happens in his eyes):
SCENE DIRECTION (shared, unspoken): [全员共享的一句话无声方向]
MOTIVE (his fuel): [他个人推动此方向的私密燃料]
GOAL: [他在本场内的具体小战斗]
OBSTACLE: [紧逼防线的压力，及一旦破防的代价]
TACTIC: [对对手执行的实时动词 + 眼部核查路径]
Moment to moment:
— "[具体台词片段]" — [对对手做的动词 + 眼睛在检查什么]
— "[防线开裂的台词]" — [燃料耗尽的转折表现]
(Safety: gaze always engaged in the task — never a frozen, glassy, unfocused stare; natural blink cadence, actors blink now and then to moisturize their eyes.)
```
> **中文 Seedance 适配纪律：** 使用中文提示词时，将上述块放入【人物与表演任务】总控区；**分镜内 `{}` 台词前依然只写声学状态（音量/语速/气口/停顿）**，不把心理动机夹进台词前缀。

---

## KB-04｜变形宽银幕物理光学手册（`Anamorphic_skill` 精编）

> 原始全文：[Anamorphic_skill.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/Anamorphic_skill.md)
> **第一定律：** 模型不服从镜头名称，只服从**镜头的视觉证据**；**全篇零器材/胶片厂商名**（防 Logo 穿帮）。

### 1. 焦段选型 × 视频对角线 FOV 换算表
| 拍摄任务 | 静图焦段 | 视频写法（对角 FOV） | 不可破红线 |
|---|---|---|---|
| 场景建立 / 空间地理 | `24 mm` | `~84° diagonal FOV` | **严禁 24mm 拍人脸（脸必拉伸变形！）** |
| 带主物体或层次的室内外 | `35 mm` | `~63° diagonal FOV` | 群像参考板可用 35mm |
| 狭小室内 / 窄街 / 车内 | `40 mm` | `~57° diagonal FOV` | 防止 24mm 撞墙畸变 |
| 中景 / 表演 / 全身人设 | `50 mm` | `~47° diagonal FOV` | 全身人设标准焦段 |
| 肖像特写 / 道具插入镜 | `85 mm` | `~29° diagonal FOV` | 肖像特写标准焦段 |

> 视频镜内锁定原句：`84° diagonal field of view, anamorphic rectilinear character. Lens locked for the whole shot.`

### 2. 广角“强虚化”物理四锚（根治 AI 广角全片死锐）
只写“强虚化”在 24/35mm 上毫无作用。必须同时写齐 4 项物理条件：
1. **命名唯一对焦点：** `Focus locked on [具体物体，如 nearest white line / edge of the first column]`；
2. **极近物距 + 机高：** `camera 1–3 m from the focus point, lens at knee / waist / chest height`；
3. **光圈全开：** `wide open`；
4. **逐层点名融化对象：** `the foreground [X] melts into creamy out-of-focus, the far [Y] dissolves into soft blur`。

### 3. 变形散景与炫光实体化（禁止空洞形容词）
```text
anamorphic bokeh with elongated vertical oval highlights on [wet floor / puddles / lamp bulbs / window glow] and a long horizontal [blue / warm-orange] streak flare off [brightest light source in frame]
```
- 散景椭圆必须是**竖向拉长（vertical oval）**；
- 炫光拉丝必须是**横向（horizontal）**，且**色温必须服从真实光源**：暖钨丝灯/火焰只能出 **`warm-orange streak flare`**，绝不能给暖灯硬配蓝拉丝（必显假）！画面无亮光源＝绝不写拉丝。

### 4. 无品牌底片匹配 × 3/4 对角机位锚 × 场景 7 步组装
- **无品牌胶片：** 夜景/室内/黄昏/钨丝灯 → `tungsten-balanced 500-speed colour negative film grain`；日景/阴天/日光 → `daylight-balanced 250-speed colour negative film, fine grain`。
- **3/4 对角空间锚：** `Three-quarter angle, camera set to one side looking diagonally [across the room / into the depth], lens at [knee / waist / chest] height[, tilted slightly up].`（一机、一侧、一高度，3/4 对角是变形景深叠层的灵魂）。
- **场景 7 步拼装序：** ① `Cinematic film still.` + 地点情绪一句 → ② 3/4 机位锚 → ③ 前景→背景陈设 → ④ `60/30/10` 色比 → ⑤ 光源/色温/方向/光比 → ⑥ 四锚对焦＋竖椭圆散景/同色炫光 → ⑦ 35mm 物理尾巴（含雨需**逆光照亮成可见雨丝**、无人物/无克隆/无水印、`Aspect ratio 2.39:1.`）。

### 5. 九大光学翻车直修速查表
| 翻车症状 | 一秒物理修法 |
|---|---|
| 全片死锐无虚化 | 命名具体对焦点 + 距焦点 1–3m + 写明 `wide open` |
| 散景变圆点 | 改写 `elongated vertical oval highlights` 并挂在具体反光物上 |
| 炫光不出现 | 在画内埋入一个明确亮光源，并指定炫光从它拉出 |
| 鱼眼/桶形畸变 | 加 `rectilinear`（线性校正），焦段退至 `35mm` |
| 人脸拉宽变形 | 误用了 24mm 拍人，立刻切回 `85mm / 50mm` |
| 出现 3D 渲染/CG 塑料感 | 完整保留 35mm 胶片尾巴 + 颗粒 + 物理环境粒子行 |
| 暖灯冒出假蓝拉丝 | 将炫光颜色改为 `warm-orange` 匹配光源色温 |
| 画面莫名印出品牌 Logo | 删掉文中所有器材/商品/胶片厂商名，全改视觉外观描述 |
| 负面词失效/反向激活 | 自然语言模型改写正向物理事实（如 `uniform tone edge to edge` 替 `no gradient`） |

---

## KB-05｜写实近身格斗武指手册（`higgsfield-fight-scene v2.4` 精编）

> 原始全量库：[higgsfield-fight-scene/SKILL.md](file:///g:/个人知识库/gemini/short-drama-kb/原始素材/higgsfield-adilinthewild/原始Skill源码/higgsfield-fight-scene/SKILL.md) ＋ 56 份参考源码（5 核心卡 + 14 本原著拆解 + 35 视频拆解）
> **适用边界：** 专攻**写实近身肉搏、街头巷战、李小龙截拳道（JKD）与叶问咏春（Wing Chun）风格**；**严禁混入 3A 仙侠/超能粒子特效打斗线**。

### 1. 四条 Seedance 血泪实测铁律（来自 `v1.4 / v1.5 / v2.0 / v2.4` 迭代日志）
1. **去武术术语（`v1.4`）：** `bai-jong / pak sao / lop sao / jeet tek` 绝不进提示词正文！模型不认识武术黑话，看到就自动回退成大开大合的烂俗古装功夫。术语只在编舞阶段查表，正文只写**身体几何＋路径＋受击物理后果**。
2. **零否定词，全正向锁定（`v1.4`）：** 写 `no high kicks / zero windup / no blocking` 会直接**反向召唤**高踢、蓄力和傻挡！必须改成纯正向状态锁：
   - 禁高踢 → `every kick stays below belt height`
   - 禁蓄力 → `the first visible motion of a limb IS the strike itself, launched from where the hands rest at guard`
   - 禁站桩/碎步退 → `stays glued forward` / `settles back into the narrow side-on stance and goes completely still`
3. **【全赛道通用王牌】非常规招式三层防先验坍缩锚（`v1.5`）：**
   - 实测发现写 `backfist` 会被模型直接坍缩成普通直拳（因为 `fist` 强激活了直拳先验）！
   - 解法——凡非常规动作必写齐 3 层：
     - **(a) 日常强视觉类比**：模型训练集里 100% 见过的高频动作（`backhand slap` 反手耳光、`tennis backhand` 网球反手抽球、`mule kick` 骡子后蹬、`stamping a heavy door shut` 一脚踹关重门、`hammer driving a nail` 铁锤砸钉）；
     - **(b) 显式接触面与掌心朝向**：明确哪个部位先撞上、掌心朝哪（如“指节背面、戴表盘那一侧先砸太阳穴，掌心朝下朝向自己”）；
     - **(c) 矢量严格一致的受击反应**：反手鞭拳必须**头向侧方猛甩（SIDEWAYS）**，直拳后仰，侧踹直飞；一旦受击方向写错，模型会反向把你的出招“掰”回普通直拳！
4. **反臃肿节拍警告（`v2.0` 回滚教训）与画风隔离（`v2.4`）：** 一拍 1–2 秒，8 秒镜头最多 4–6 拍（含 1–2 拍静止），**不要在一个打击里堆砌过度臃肿的五阶段微操**（会导致关键动作事实被模型丢弃）；动漫冲击帧必须做物理隔离，不污染写实肉搏引擎。

### 2. 截拳道（JKD）vs 咏春（Wing Chun）屏幕视觉对照（可做门派对决！）
| 维度 | 截拳道（JKD · 默认） | 咏春（Wing Chun · 触发词：Wing Chun / Ip Man） |
|---|---|---|
| **起手架势** | **窄侧身强侧在前**（右肩右脚在前、后脚跟微抬悬空、击剑式轻弹性） | **窄正面正对**（双脚略宽于髋、脚尖内扣微夹膝、双手叠守胸口中线、双肘沉贴肋部） |
| **距离与黏性** | 四距离灵活进退（踢→拳→封手→不恋缠斗） | 贴身寸步死粘不放（半鞋长平推跟进步） |
| **核心节奏** | **碎节奏（Broken Rhythm）**：`死静 → 爆发截击（2–4 拍终结）→ 完整 1 秒死静` | **连续压迫（“缝纫机”）**：接触桥手 → 2–3 拍粘手变招 → 中线日字连环冲拳直推撞墙 |
| **拳法特征** | 零蓄力直刺前手拳（竖拳）、指戳眼、反手鞭拳 | 胸口中线短活塞连环冲拳（每秒 3–4 拳，肘擦肋骨） |
| **腿法特征** | 腰带以下低侧踹截膝（脚外刃/脚跟先行） | 中线正面直踩腿（平脚底像踹合重抽屉一样直蹬大腿/膝） |

### 3. 六大即用写实编舞节拍模板（`P1–P6`）
- **`P1` 单击截击（4–6s）：** 侧身静止 → 敌抡大摆拳蓄力 → **敌刚抬肩刹那前手直拳截中下巴（敌拳死在半路）** → 敌踉跄倒地 → 主角回窄侧身死静。
- **`P2` 踢进拳结（6–8s）：** 弧线滑步 → 敌上步瞬间低侧踹截前膝 → 膝折前扑 → 迎面直拳/短勾下巴 → 敌倒掠身侧 → 死静。
- **`P3` 封手连打（6–8s）：** 敌直拳 → 后掌拍按压住敌护手（拍手）同时前拳从空当穿击（**同拍同动，非先挡后打**）→ 抓腕向己方腰侧猛拉（拉手）撞上迎面反手鞭拳 → 放手死静。
- **`P4` 中线连环推进（4–6s）：** 截击致敌失衡 → 胸口中线竖拳连环如脚踏车活塞推进 + 小步吃距 → 侧踹胸口击飞 2–3 米撞货架/墙面。
- **`P5` 一打二空间排线（8–12s，2 镜）：** 绝不同时硬扛两人！走弧线让两名敌人排成一条纵线（1 号挡住 2 号）→ 镜 1 击倒 1 号正好绊/挡 2 号 → 镜 2 趁 2 号跨过时迎面低截踹或封手。
- **`P6` 徒手夺匕首（6–10s）：** **首动绝不用手抓刀！** 切斜角闪出刺线 + 低侧踹持刀侧膝盖 → 双手合锁持刀手腕（拉手）+ 肘砸小臂 → 刀落地 → 直拳/侧踹拉距死静。

### 4. 核心全局风格锁原句（置尾，字字不变）
- **JKD 版：**
  > `FIGHT STYLE LOCK: every kick stays below belt height; every punch travels a short straight line launched from where the hands already rest at guard — the first visible motion of a limb IS the strike itself; between exchanges the fighter is completely still in his narrow side-on stance; the fight is short straight lines and long stillness.`
- **Wing Chun 版：**
  > `FIGHT STYLE LOCK: every kick stays below belt height; every punch is a short straight piston fired from the center of his chest, elbows close to the ribs; he stays square-on and narrow, walking forward in small flat steps; the fight is one vertical line and relentless forward pressure.`
- **音频必配铁律：** 每次击打的声音必须写进封闭 `AUDIO` 列表，否则 Seedance 会把肉搏出成静音哑剧！
- **50 份原著/视频深度拆解源库路由（位于 `原始Skill源码/higgsfield-fight-scene/references/sources/`）：**
  - 成熟截拳道总纲 → `01-tao-of-jkd.md`、`05`（假动作/反击）、`07`（进阶连招与 3–4 相分镜照片）
  - 宗师镜头神态与静态长镜摄影原则 → `02-filosofia-i-duh-boytsa.md`
  - 反派“错误站姿”库（15 种反衬主角用）→ `03-fm1-priemy-samooborony.md`
  - 徒手对刀/棍/群战/地面脱身（50 套）→ `06-fm4-osvoenie-priemov.md`
  - 咏春一二三阶 + 木人桩 116 式与声响节奏（`slap-tok-boom`）→ `13`–`16`
  - 实时节奏动力学（23 部 JKD + 12 部咏春 YouTube 逐帧拆解）→ `09-video-tutorials.md`、`17-wc-video-tutorials.md`

---

## KB-06｜Stage 2：多镜导演拍摄、V2V 二次多机位覆盖与收割工程

### 1. 精选精炼版 Seedance 2.5 场景结构（去 5 万字注水，保留全套硬控制块）
取 Adila 16 模块的骨架精华，**压缩到你最稳的 10–15 秒 / 中文高密表达**：
1. **`SCENE CONTEXT`（场境总述）**：时长、画幅、核心事件、情绪弧线起点与终点。
2. **`LIGHT LOCK — ABSOLUTE`（绝对光锁，夜景/夜店/多频闪场必填）**：锁死全场唯一实用光源与周期性灯光节奏（如频闪每 3 秒、火柱每 5 秒且永不出现在切镜首帧），严禁自动加光。
3. **`ACTIVE REFERENCES`（严苛外科剥离合同）**：逐条声明每个 `@char_*_video_v1` / `@loc_*` / `@prop_*` **“只继承什么 ＋ 明确不继承什么（`not inherited`：不继承棚拍背景、不继承参考图机位角度、不继承原图烟雾）”**，并可写入**分时段生效窗**（如“人类头颅保留至 16.9s，人类双手保留至 7.6s”）。
4. **`DIALOGUE — VERBATIM AND COMPLETE`（台词霸权律，多镜对白场王牌）**：
   > `Exactly N spoken lines, each spoken once, word for word, TO ITS LAST WORD — no line shortened, swallowed or cut off by an edit or an impact; if timing drifts, the words win.`（如果节奏漂移，**以完整说完台词为准**，绝不因硬卡时间戳切吞半句！）
5. **`LOCATION MAP & FIRST FRAME`（空间地图与首帧落位）**：定义房间四壁（如沙发墙 / 书桌侧 / 窗侧 / 门墙）与 0 秒人物朝向。
6. **`OPTICS & CAMERA`（对角 FOV 与摄影机策略）**：景别对角 FOV、镜头固定/手持强度、是否允许甩镜。
7. **`ACTING TASKS`（Tigran 活眼表演任务块，重文戏启用）**：见 KB-03。
8. **`ACTION TIMING / SHOT 1..N`（逐镜动作时间轴 + 显式 `HARD CUT.`）**。
9. **`PHYSICS / AUDIO`（物理连续性、战损不可逆留存、封闭写实声场列表）**。
10. **`HOLD FOR THE FULL TIMELINE` / `FIGHT STYLE LOCK`（尾段总约束锚）**：用 3–5 句高密度正面硬锁收口（无字幕、无 BGM、战损不重置、关键道具终态）。

### 2. 【王牌工程 1】2D 高位平面站位图注入法（Blocking Diagram `@Image 1`，参考 Prompt #32 + #33）
不用打开 Blender 也能 100% 锁死复杂打斗/群戏的初始几何站位：
1. 先用 Prompt #32 生成 10s 空房 5 视角静态视频，截出一张**高位俯瞰空房图**；
2. 在该图上简单摆/画出双方 0 秒起始位置与朝向（如 Victor 背靠红沙发居中，Adam 在玻璃茶几靠门一侧相距 2.5 米对峙），作为 `@Image 1` 挂载；
3. 在 `REFERENCES` 首段签下**单职剥离合同**：
   > `@Image 1 — the BLOCKING REFERENCE: ... This image defines ONE thing: WHERE the two of them stand relative to the furniture at 0s and which way they face. Everything else about it stays in the image — its camera angle, its height, its framing, its lens, its light and its moment: the pass opens on an extreme close-up..., every camera position comes from the shot list below.`

### 3. 【王牌工程 2】V2V 多机位二次覆盖重拍（`RE-COVERAGE`，参考 Prompt #34）
**这是整篇文章含金量最高、最接近好莱坞实拍“多机位 Coverage”的颠覆性技巧！**
- **场景：** 你已经抽到一条动作、节奏、受力、房间破坏都非常完美的 30 秒打斗成片（记为 `@Video 1`，例如 Prompt #33 的近景升格暴击版），但全片都是平视近景、缺空间感与镜头张力。
- **操作：** 把 `@Video 1` 喂回 Seedance 2.5，执行 **V2V `RE-COVERAGE`**——**100% 锁定原视频的动作、招式顺序、空间位移、家具破坏与造型，但 100% 剥离原视频的机位、景别、剪辑点、变速与音轨**，用一套全新的疯狂机位（如 **7 组 25°–35° 荷兰角 + 穿透前景酒杯/玻璃桌底仰拍/穿过绿台灯/沙发扶手后/天花板角落俯拍/门框暗处窥视** 的**常速双人中全景**）把同一场打斗重拍一遍！
- **标准核心指令骨架：**
  ```text
  [TITLE] — RE-COVERAGE of the reference video. 30.0 s.
  @Video 1 is the SOURCE: the same fight, the same two fighters, the same room, the same thirty seconds — every movement they make in @Video 1 they make here, at the same second, in the same place in the room, with the same result.
  What is NEW is the CAMERA and the SPEED.
  REFERENCES:
  @Video 1 — the SOURCE VIDEO: the ACTION of this pass, second for second. It is a MOTION and PERFORMANCE reference: its camera angles, its framing, its close-ups, its cuts, its speed changes and its soundtrack stay in the video — every angle of this pass is a different one and every second of this pass runs at real speed.
  THE CAMERA — seven shots, one operator, raw handheld, and every angle STRANGE: DUTCH ANGLES tipped 25–35°, wide and medium shots THROUGH OBJECTS (through decanter/glasses, up through glass tabletop, past desk lamp, over sofa arm, from ceiling corner, through dark doorway, from floor between feet). Both men stay in frame in every shot.
  SHOT 1 (0.0–4.4s) ... SHOT 7 (26.4–30.0s)
  ```
- **剪辑核爆效果：** 进剪辑软件把 **Pass A（近景慢放拳拳到肉）** 与 **Pass B（荷兰角穿物中全景常速）** 同轴叠轨混剪——因为动作时间轴严格同源，切镜丝滑度直接拉满到院线实拍水准！

### 4. 【王牌工程 3】前景遮挡藏变身（In-Camera Occlusion Morph，Scene 4B.2）
遇到“角色原地变身怪物/换装”等 AI 最易畸变抽风的镜头时：
- **绝不硬正面展示实时肉体变形！**
- 设计一次前景人物走位（如 Adam 背影近景横向走过镜头，把后方的 Victor 物理挡严 0.7 秒）：
  - 遮挡前（`0.0–16.9s`）：严格锁死人类视频素 `@char_victor_video_v1` + 额头弹孔静图 `@char_victor_wound_image_v1`；
  - 完全遮挡瞬（`16.9–17.6s`）：后台切换绑定；
  - 遮挡移开后（`17.6–30.0s`）：显式锁死变身形态静图 `@char_victor_werewolf_image_v1` 出画！

### 5. 【王牌工程 4】`Forward Extend` 无缝续拍绝杀 ＋ 一词多抽剪辑收割法
- **`Forward Extend`（Prompt #35）：** 在选中成片的真实尾帧上直接续拍 10 秒一镜到底。首段**用客观物理事实原样复述源视频尾帧瞬间**（谁在哪、哪只手扣在下巴、哪只手按在后脑、头已转过四分之一、脸部旧伤位置），再写 0.0–10.0s 的发力抵抗→终结动作→慢推至主角面部特写定格。
- **一词多抽收割策略（Multi-Take Harvest）：**
  - 多镜对话戏（如电话戏 Scene 1.1、对峙戏 Scene 4A）：同一条高约束提示词生成 2–6 条，**不追求某一条 30 秒全对**，而是逐条验收“Take 1 的 0–3s 开门、Take 2 的 3–8s 对白、Take 3 的反打怒笑”，进剪辑台拼成 100 分成片；
  - 一镜到底打斗（如走廊 5v1 Scene 3.2）：若前半神、后半崩，生成 2 条，**专门在高速甩镜动态模糊（whip-pan blur）或身体掠过镜头处隐藏剪辑接缝**！

---

## KB-07｜可供反写干货/自媒体爆款文章的 4 大切入角度

1. **《AI 拍打戏如何做到“多机位双轨混剪”？拆解海外导演的 V2V Re-Coverage 神招》**
   - 切入点：对比单机位抽卡 vs “先抽一条近景暴击母版 → 喂回 Seedance 2.5 剥离机位与变速、用 7 组荷兰角穿透酒杯/桌底重拍常速中全景 → 双轨同轴混剪”，直接降维打击国内单轨拼凑流。
2. **《为什么你给 Seedance 写“不要高踢、不要蓄力”反而满屏高踢蓄力？56 份武术 Skill 源码揭开的 3 条模型潜规则》**
   - 切入点：深挖 `higgsfield-fight-scene` 的 `v1.4` 粉红大象效应、`v1.5` 反手拳坍缩直拳（用网球反手/反手耳光+接触面+矢量反应破解）与 `v2.0` 臃肿节拍反噬实证。
3. **《别再拿静图硬顶整部短剧了！用“活体视频角色素（Video Element）+ 多图单职 Deslop 洗图”锁死全片脸和原声》**
   - 切入点：拆解 Stage 1 从照片→双面板→Seedream 5.0 四图单职去塑料感→真人自录干声生成动态角色参考视频的完整工业链。
4. **《为什么 90% 的 AI 短剧演员都是“玻璃死眼”？拆解让角色大脑活起来的 Tigran 五阶表演法》**
   - 切入点：揭秘“别加眼神光，要给眼睛派实时核查任务”、“全员共享无声方向＋不同动机燃料”、“没人演哭戏、人人演憋住不哭，观众才会哭”。
