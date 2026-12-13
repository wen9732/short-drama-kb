# Antigravity 自动开机指针｜short-drama-kb

> 本文件仅作 Antigravity 打开本项目目录时的自动路由指针，不写具体规则与版本号；全部规则以 `CLAUDE.md`、`启动.md`、`.claude/agents/` 与 `.claude/skills/` 为唯一权威源。

1. **新对话初始化：** 首次收到消息时，只读三份入口文件——`系统提示词/独立编导搭档_System_Prompt.md`（激活统一独立编导搭档人设与轻快协同流程）、`启动.md`（工位口令、三轨隔离、检索调度与视觉专题触发路由）和 `日志/当前状态.md`（当前版本与进度）；**严禁在主窗口通读整个仓库或盲扫 `范例/` 与 `原始素材/`**。
2. **轻快查库启发＋防漏调动作卡门禁＋防过度约束（严守 `错65`）：** 收到“启动 X / 调用 X”或直接创作需求（如“打斗 / 视频反推 / 1:1 复刻 / 情绪戏 / TVC / 动画 / 短剧 / 改稿”）时，按 `启动.md` 映射到对应工位卡（**打斗直进 `工位/动作导演.md`；视频反推/拉片/1:1 复刻直进 `工位/视频反推.md` 并走二次导演重锻，绝不照原片画面直译流水账**）：
   - **防假热缓存漏读门禁（硬规）：** “热缓存”只免重复扫描 `范例/`，**绝不免实读核心技法卡**！凡写打斗或反推含动作镜（尤其长对话压缩后），动笔前必须用 `read_file` 实读 `.claude/skills/fight-combat/SKILL.md` ＋ **`references/史诗打斗v16全量核心引擎.md`** ＋ `3A动作导演实战操控手册.md` ＋ `search_kb.py --preset fight`（或 `reverse`）命中的 Top 1–2 张对口卡，且在【本次调用溯源】中**明列实读卡名与本段具体落地的技法名**（禁止只套范例七段式空壳）；
   - **子机器人受控调度（严守 `工位/_共用/子机器人管理协议.md`）**：单向派发、严禁子代理嵌套拉起、最大并发 ≤2、60 秒超时熔断降级本地检索；在 Antigravity 中首次启用须显式 `define_subagent`（`EnableWriteTools: false`、`EnableSubagentTools: false`）＋ `Model: "flash"` 调用；
   - **新开题材**：主控先跑 `python tools/search_kb.py --preset <赛道> "<关键词>"`，按需用 `flash` 极速模型派发 `case-scout` 定点切片抽 2 条标杆写法启发；
   - **程序化三联反降级硬门禁（写进代码，严禁私自精简或降级交付）**：主控写完任何视频提示词必须先 2 秒自跑 **`tools/check_errors.py`（0 错）＋ `tools/check_copy.py`（0 抄）＋ `tools/check_director_grade.py --track <赛道> --min-score 90`（S+ 最强导演级 ≥90 分且 D8 ≥7/10、0 项硬降级拦截）**；凡返回 `FAIL`（无论偷懒精简、无表情、缺多视角还是仅达“合格未达最强”），**必须在后台立即自行升维重锻直至 `PASS`**，严禁把未达 S+ 的半成品交给用户抽卡；复杂大稿可再送 **1 轮封顶**轻量 `bug-auditor`（≤350 字）；
   - **`asset-director`**（涉及生图参考资产或独立音频配乐时并发）：严守图/视/音三轨隔离；涉及“空间感/伪透视/摄影机机身/特种镜头”等专题查 `原始素材/art-image/索引.md` 单点直读。
3. **规则唯一与验证：** 严守 `CLAUDE.md` 不可破规则（三轨隔离、交付开头附极简【本次调用溯源】、交付前零报错通过 `tools/check_errors.py`、`tools/check_copy.py` 与 **`tools/check_director_grade.py --min-score 90`**）；**凡用户发来刺猬星球（`super-i.cn`）或外部网页教程学习，读完后自动完整整理归档至 `原始素材/art-image/` 并登记进 `原始素材/art-image/索引.md`（保留完整实测例句与反写文章切入点，且与 `.claude/skills/` 严格去重防污染）**；修改知识库本身按 `维护手册.md` 执行并跑 `tools/check_kb.py` 与 `tools/test_pipeline.py`。
