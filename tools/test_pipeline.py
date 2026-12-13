#!/usr/bin/env python3
"""一键全链路自动体检脚本（v4.7）：覆盖子机器人治理与工位 DAG 零成环、全 9 大赛道与核心 Skill 100% 覆盖、
全 9 预设 CLI 毫秒级延迟与定点切片实跑、恶意坏稿防放水×错65防过度约束双盲对抗、全工位上下文载荷预算与核心工具自检。

用法：
  python tools/test_pipeline.py
"""
import glob
import os
import re
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import check_errors  # noqa: E402
import search_kb  # noqa: E402

PATH_RE = re.compile(r"`([^`\n]+\.[a-z0-9]+)`")
FORBIDDEN_TOOLS = {"write_file", "edit_file", "delete_file", "invoke_subagent", "define_subagent", "swarm"}
LEGACY_LOCK_PHRASES = ("未过裁判不交付", "判 `REJECT` 必须返修", "≤1,000 字", "错误速查.md`（24 问")


def read_text(rel_path):
    with open(os.path.join(ROOT, rel_path), encoding="utf-8") as f:
        return f.read()


def run_cli(args, timeout=15):
    t0 = time.perf_counter()
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
    )
    ms = (time.perf_counter() - t0) * 1000.0
    return proc.returncode, proc.stdout, proc.stderr, ms


def suite_subagent_and_dag():
    """1. 子机器人管理协议、全赛道分流权限、旧死锁清零与工位 DAG 零成环体检"""
    errs = []
    info = []

    proto_rel = "工位/_共用/子机器人管理协议.md"
    if not os.path.exists(os.path.join(ROOT, proto_rel)):
        errs.append(f"缺少协议文件：{proto_rel}")
    else:
        ptext = read_text(proto_rel)
        for kw in ("单向", "60", "700", "350", "1 轮", "DISCUSS", "三轨"):
            if kw not in ptext:
                errs.append(f"{proto_rel} 缺少核心治理条款关键字：{kw}")
        info.append(f"管理协议就绪（{len(ptext)} 字）")

    # 子机器人权限与全赛道分流审计
    agents = sorted(glob.glob(os.path.join(ROOT, ".claude", "agents", "*.md")))
    if len(agents) < 3:
        errs.append(f".claude/agents/ 数量异常（仅 {len(agents)} 个）")
    for af in agents:
        rel_a = os.path.relpath(af, ROOT).replace("\\", "/")
        stem = os.path.splitext(os.path.basename(af))[0]
        txt = open(af, encoding="utf-8").read()
        fm = re.match(r"^---\n(.*?)\n---", txt, re.S)
        if not fm:
            errs.append(f"{rel_a} 缺少 frontmatter")
            continue
        tm = re.search(r"^tools:\s*(.+)$", fm.group(1), re.M)
        if not tm:
            errs.append(f"{rel_a} 缺少 tools 声明")
        else:
            tools = {t.strip() for t in re.split(r"[,，\s]+", tm.group(1).strip()) if t.strip()}
            bad = sorted(tools & FORBIDDEN_TOOLS)
            if bad:
                errs.append(f"{rel_a} 存在越权/嵌套工具：{', '.join(bad)}")
        if stem == "case-scout" and "700" not in txt:
            errs.append(f"{rel_a} 缺少 700 字封顶")
        if stem == "bug-auditor":
            for kw in ("350", "DISCUSS", "打斗 / 视频反推", "通用剧 / 真人情绪", "动画 / 拟人 IP"):
                if kw not in txt:
                    errs.append(f"{rel_a} 缺少关键全赛道审核项：{kw}")
            if "1 轮" not in txt and "1轮" not in txt:
                errs.append(f"{rel_a} 缺少 1 轮封顶")
        if stem == "asset-director" and "三轨" not in txt:
            errs.append(f"{rel_a} 缺少三轨隔离声明")
    info.append(f"子机器人审计通过（{len(agents)} 个：零写盘/零嵌套＋bug-auditor 全赛道分流就绪）")

    # 工位 DAG 成环检查 + 旧 v4.0 死门锁清零 + 7 大创作工位接口齐备
    stations = sorted(glob.glob(os.path.join(ROOT, "工位", "*.md")))
    active_stations = {"动作导演.md", "视频反推.md", "导演.md", "情绪导演.md", "动画导演.md", "美学图像.md", "音效配乐1.5.md"}
    graph = {}
    for sf in stations:
        s_rel = os.path.relpath(sf, ROOT).replace("\\", "/")
        s_name = os.path.basename(sf)
        raw = open(sf, encoding="utf-8").read()
        for bad_old in LEGACY_LOCK_PHRASES:
            if bad_old in raw:
                errs.append(f"{s_rel} 仍残留旧 v4.0 死锁词：{bad_old}")
        if s_name in active_stations:
            if "--preset" not in raw:
                errs.append(f"{s_rel} 未绑定 search_kb --preset 接口")
            if "实读" not in raw:
                errs.append(f"{s_rel} 缺少防假热缓存实读门禁")
            if "溯源" not in raw:
                errs.append(f"{s_rel} 缺少交付【本次调用溯源】要求")
        secs = {}
        cur = None
        for line in raw.splitlines():
            m = re.match(r"^##\s+(\S+)\s*$", line)
            if m:
                cur = m.group(1)
                secs[cur] = []
            elif cur:
                secs[cur].append(line)
        for line in secs.get("必读", []):
            for p in PATH_RE.findall(line):
                if p.startswith(("范例/", "原始素材/")):
                    errs.append(f"{s_rel} 必读违规夹带大体积库：{p}")
        edges = []
        for k in ("必读", "按需"):
            for line in secs.get(k, []):
                for p in PATH_RE.findall(line):
                    pn = p.replace("\\", "/")
                    if pn.startswith("工位/") and not pn.startswith("工位/_共用/") and pn.endswith(".md"):
                        edges.append(pn)
        graph[s_rel] = sorted(set(edges))

    state = {}

    def dfs(u, path):
        state[u] = 1
        for v in graph.get(u, []):
            if state.get(v) == 1:
                errs.append("工位 DAG 成环：" + " -> ".join(path[path.index(v):] + [v]))
            elif state.get(v) is None and v in graph:
                dfs(v, path + [v])
        state[u] = 2

    for u in graph:
        if state.get(u) is None:
            dfs(u, [u])
    info.append(f"全工位检查完成（{len(stations)} 张工位卡，0 有向环，0 旧 v4.0 死锁，7/7 创作工位接口齐备）")
    return errs, info


def suite_coverage():
    """2. 六大核心 Skill 100% references 覆盖 × 首页压舱石 × 全 8 赛道接口闭环"""
    errs = []
    info = []

    # 核心 Skill 的 SKILL.md 100% 覆盖各自的 references/
    full_cov_skills = ("fight-combat", "exec-seedance25", "cam-shot", "cam-transitions", "exec-cg-animation", "art-image", "audio-seed")
    cov_summary = []
    for sk in full_cov_skills:
        ref_dir = os.path.join(ROOT, ".claude", "skills", sk, "references")
        sk_md = read_text(f".claude/skills/{sk}/SKILL.md")
        refs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ref_dir, "*.md")))
        miss = [r for r in refs if r not in sk_md]
        if miss:
            errs.append(f"{sk}/SKILL.md 漏挂参考卡（{len(miss)}/{len(refs)}）：{', '.join(miss)}")
        cov_summary.append(f"{sk} {len(refs)-len(miss)}/{len(refs)}")
    info.append("核心 Skill 100% 覆盖：" + "｜".join(cov_summary))

    # 6 张主卡首页实战压舱石校验（v4.8 补齐 cam-shot 压舱石）
    ballast_skills = (
        ".claude/skills/fight-combat/SKILL.md",
        ".claude/skills/exec-seedance25/SKILL.md",
        ".claude/skills/cam-shot/SKILL.md",
        ".claude/skills/perf-restrained/SKILL.md",
        ".claude/skills/perf-explosive/SKILL.md",
        ".claude/skills/exec-cg-animation/SKILL.md",
    )
    for bp in ballast_skills:
        if "压舱石" not in read_text(bp):
            errs.append(f"{bp} 缺少首页《实战压舱石》")
    info.append(f"首页实战压舱石就绪（{len(ballast_skills)}/6 张主卡全覆盖）")

    # 动作导演 13/13 四端闭环校验
    fight_refs = sorted(
        os.path.basename(p)
        for p in glob.glob(os.path.join(ROOT, ".claude", "skills", "fight-combat", "references", "*.md"))
    )
    for label in ("工位/动作导演.md", "系统提示词/导出/动作导演.md"):
        content = read_text(label)
        miss = [r for r in fight_refs if r not in content]
        if miss:
            errs.append(f"{label} 漏挂打斗卡：{', '.join(miss)}")
    preset_fight_refs = {os.path.basename(p) for p in search_kb.PRESETS["fight"]["skill_refs"]}
    miss_pf = [r for r in fight_refs if r not in preset_fight_refs]
    if miss_pf:
        errs.append(f"search_kb --preset fight 漏挂打斗卡：{', '.join(miss_pf)}")

    # 启动路由与全 8 预设校验
    boot_txt = read_text("启动.md")
    for st in ("工位/动作导演.md", "工位/视频反推.md", "工位/导演.md", "工位/情绪导演.md", "工位/动画导演.md", "工位/美学图像.md", "工位/音效配乐1.5.md"):
        if st not in boot_txt:
            errs.append(f"启动.md 未挂载入口：{st}")
    if len(search_kb.PRESETS) < 8:
        errs.append(f"search_kb.PRESETS 数量不足（仅 {len(search_kb.PRESETS)} 个）")

    # 美学图像外汇剥离合同交接门禁
    if "外科剥离合同" not in read_text("工位/美学图像.md"):
        errs.append("工位/美学图像.md 缺少向视频线交接的《@图片N 外科剥离合同》要求")
    info.append(f"启动路由、动作 13/13、美学剥离合同与全 {len(search_kb.PRESETS)} 赛道预设闭环 ✓")
    return errs, info


def suite_cli_and_slices():
    """3. 全 8 大赛道预设 CLI 毫秒延迟 × 核心定点切片非空实跑"""
    errs = []
    info = []

    cases = [
        ("preset fight", ["tools/search_kb.py", "--preset", "fight", "巨物 重甲 近战 拆招 受力"], 800, 9000, "3A动作导演实战操控手册.md"),
        ("preset reverse", ["tools/search_kb.py", "--preset", "reverse", "拉片 1:1 复刻 站桩 滑步"], 800, 9000, "视频反推与二次重锻工作流.md"),
        ("preset drama", ["tools/search_kb.py", "--preset", "drama", "短剧 转场 遮挡换人 行走换装 旋转跨年代"], 800, 9000, "导演实战转场进阶句式库.md"),
        ("preset emotion", ["tools/search_kb.py", "--preset", "emotion", "克制 哭戏 分手 对峙 留白"], 800, 9000, "perf-restrained/SKILL.md"),
        ("preset tvc", ["tools/search_kb.py", "--preset", "tvc", "广告 唯美 质感 运镜"], 800, 9000, "分镜式写法.md"),
        ("preset anime", ["tools/search_kb.py", "--preset", "anime", "拟人动物 毛毡 定格 混媒"], 800, 9000, "exec-cg-animation/SKILL.md"),
        ("preset image", ["tools/search_kb.py", "--preset", "image", "三视图 四宫格 影调 伪透视"], 400, 9000, "电影感生图流派与分模型模板.md"),
        ("preset audio", ["tools/search_kb.py", "--preset", "audio", "配乐 音效 音色 声音桥"], 300, 9000, "音效武器库映射与配乐编排库.md"),
        ("preset cinema", ["tools/search_kb.py", "--preset", "cinema", "四拍合一 变焦推进 短剧强视感 空间限位 反规则"], 600, 9000, "情绪节奏卡点与反平淡接口.md"),
        ("preset script", ["tools/search_kb.py", "--preset", "script", "悬念 反转 台词 电影剧本"], 500, 9000, "script-master-index.md"),
        ("preset fight v4.8", ["tools/search_kb.py", "--preset", "fight", "技能轨迹 追逐割草 绝杀 朴实档 蹬空爆步"], 800, 9000, "受力破坏与特效.md"),
        ("slice A07", ["tools/search_kb.py", "--slice", "范例/动作-打斗/07_长枪战异魔_高密物理力学与截停掷枪CG.md", "--item", "1"], 400, 3500, "定点切片"),
        ("slice 500式纳米系", ["tools/search_kb.py", "--slice", ".claude/skills/fight-combat/references/国漫七系特效视觉内核库.md", "--item", "纳米系"], 1500, 3500, "311. 微尘群"),
    ]
    timings = []
    for name, cmd, min_len, max_len, needle in cases:
        rc, out, err, ms = run_cli(cmd)
        if rc != 0:
            errs.append(f"{name} 执行失败 rc={rc}：{err.strip()[:120]}")
            continue
        n = len(out)
        if n < min_len:
            errs.append(f"{name} 输出过短/空切（{n} 字 < {min_len} 字）")
        if n > max_len:
            errs.append(f"{name} 输出超载可能膨胀主上下文（{n} 字 > {max_len} 字）")
        if needle not in out:
            errs.append(f"{name} 未命中关键内容「{needle}」")
        if ms > 3000:
            errs.append(f"{name} 响应偏慢（{ms:.0f} ms > 3000 ms）")
        timings.append(f"{name}({ms:.0f}ms/{n}字)")
    info.append("前半 5 项：" + " · ".join(timings[:5]))
    info.append("后半 5 项：" + " · ".join(timings[5:]))
    return errs, info


def suite_adversarial_combat():
    """4. 恶意坏稿防放水（标准块 + 裸时间戳 + 散文一镜）× 错65 防过度约束双盲对抗"""
    errs = []
    info = []

    bad_fenced = (
        "```\n10秒，16:9。\n"
        "分镜一（0-5秒）｜石柱倒塌砸向地面，他跃上断石柱奔跑；双刃死死咬合，硬架后再硬碰再全速对撞。\n"
        "分镜二（5-10秒）｜最后镜头减速停在双人对峙。\n"
        "不要字幕，不要背景音乐。\n```"
    )
    e_a, _ = check_errors.check(bad_fenced)
    if len(e_a) < 3:
        errs.append(f"Case A（标准块坏稿）拦截不足：仅 {len(e_a)} 错 → {e_a}")

    bad_bare = (
        "10秒，16:9。\n"
        "0-2秒：重甲战士与5.5 米巨兽相距十米站桩。\n"
        "2-7秒：双刃死死咬合僵持不动，毫无破防。\n"
        "7-10秒：镜头减速停在对峙。\n"
        "不要字幕，不要背景音乐。"
    )
    e_b, n_b = check_errors.check(bad_bare)
    if len(e_b) < 2:
        errs.append(f"Case B（裸时间戳稿）放水：仅 {len(e_b)} 错 → {e_b}")
    if not any("5.5 米" in n for n in n_b):
        errs.append("Case B（裸时间戳稿）漏检带小数空格的抽象米数「5.5 米」")

    bad_prose = (
        "15秒，16:9。黑甲战士贴脸扑向魔皇，双刃死死咬合僵持不动，"
        "石柱崩塌后他直接跃上断柱奔跑，最后镜头缓拉停在两人对峙。不要字幕，不要背景音乐。"
    )
    e_c, _ = check_errors.check(bad_prose)
    if len(e_c) < 3:
        errs.append(f"Case C（无时间戳散文稿）拦截不足：仅 {len(e_c)} 错 → {e_c}")

    clean_v44 = (
        "```\n8秒，16:9。\n"
        "0-2秒：雨夜废弃船厂，林川缓步踏入水洼，拇指推开刀镡，冷眼起势。\n"
        "2-5秒：贴地低机位甩跟，他单手拔刀错身重劈破甲，接触瞬闪黑白红三色冲击帧，碎甲横飞砸穿铁皮墙。\n"
        "5-8秒：敌刃断飞扎地，0.8秒慢镜收刀入鞘，刀柄落定，雨水沿刃尖滴落。\n"
        "不要字幕，不要背景音乐。\n```"
    )
    e_d, _ = check_errors.check(clean_v44)
    if e_d:
        errs.append(f"Case D（合规高燃稿·错65防过度约束）被误杀报错：{e_d}")

    info.append(f"坏稿拦截：标准块 {len(e_a)} 错 / 裸时间戳 {len(e_b)} 错 / 散文一镜 {len(e_c)} 错；合规高燃稿（前戏+三色冲击帧+慢镜收刀）{len(e_d)} 错 ✓")
    return errs, info


def suite_context_budget():
    """5. 全工位上下文载荷预算监测"""
    errs = []
    info = []

    def sum_chars(paths):
        return sum(len(read_text(p)) for p in dict.fromkeys(paths) if os.path.exists(os.path.join(ROOT, p)))

    boot_files = [
        "GEMINI.md",
        "系统提示词/独立编导搭档_System_Prompt.md",
        "启动.md",
        "日志/当前状态.md",
    ]
    boot_c = sum_chars(boot_files)
    if boot_c > 30000:
        errs.append(f"开机最小载荷超标：{boot_c} 字 > 30,000 字")

    def station_must_chars(card_rel):
        raw = read_text(card_rel)
        in_must = False
        files = ["启动.md", card_rel]
        for line in raw.splitlines():
            if re.match(r"^##\s+必读\s*$", line):
                in_must = True
                continue
            if re.match(r"^##\s+", line):
                in_must = False
            if in_must:
                files.extend(PATH_RE.findall(line))
        return sum_chars(files)

    monitored = [
        ("动作导演", "工位/动作导演.md"),
        ("视频反推", "工位/视频反推.md"),
        ("通用导演", "工位/导演.md"),
        ("情绪导演", "工位/情绪导演.md"),
        ("动画导演", "工位/动画导演.md"),
        ("美学图像", "工位/美学图像.md"),
        ("音效配乐1.5", "工位/音效配乐1.5.md"),
    ]
    parts = []
    for label, rel in monitored:
        c = station_must_chars(rel)
        if c > 100000:
            errs.append(f"{rel} 必读超红线：{c} 字 > 100,000 字")
        parts.append(f"{label} {c:,}字")

    info.append(f"开机最小 {boot_c:,} 字（~{int(boot_c*0.7):,} tok）")
    info.append("7 大工位必读：" + "｜".join(parts))
    return errs, info


def suite_core_selftests():
    """6. 核心验错、检索与程序化导演反降级门禁内置自检"""
    import check_director_grade
    errs = []
    info = []
    if not check_errors.selftest():
        errs.append("check_errors.selftest() 失败")
    if not search_kb.selftest():
        errs.append("search_kb.selftest() 失败")
    if not check_director_grade.selftest():
        errs.append("check_director_grade.selftest() 失败")
    info.append("check_errors + search_kb + check_director_grade(v5.0 S+反降级门禁) 三绿灯 ✓")
    return errs, info


def main():
    t_all = time.perf_counter()
    suites = [
        ("1. 子机器人治理、旧死锁清零与工位 DAG 零成环", suite_subagent_and_dag),
        ("2. 六大 Skill 100% 覆盖、首页压舱石与全 9 赛道闭环", suite_coverage),
        ("3. 全 9 预设 CLI 毫秒延迟与定点切片实跑", suite_cli_and_slices),
        ("4. 恶意坏稿防放水 × 错65 防过度约束双盲对抗", suite_adversarial_combat),
        ("5. 全工位上下文载荷预算监测", suite_context_budget),
        ("6. 核心工具内置自检", suite_core_selftests),
    ]
    total_errs = []
    ver_m = re.search(r"当前版本：(v[\d.]+)", read_text("CLAUDE.md"))
    ver_str = ver_m.group(1) if ver_m else "v4.x"
    print(f"=== short-drama-kb {ver_str} 全赛道接口一键自动体检 ===")
    for title, fn in suites:
        errs, info = fn()
        status = "PASS" if not errs else "FAIL"
        print(f"[{status}] {title}")
        for line in info:
            print(f"       · {line}")
        for e in errs:
            print(f"       ✗ {e}")
        total_errs.extend(errs)

    elapsed = (time.perf_counter() - t_all) * 1000.0
    print(f"=== 总结：{len(suites)} 项全赛道体检完成（耗时 {elapsed:.0f} ms），{'全部通过 (0 错)' if not total_errs else f'发现 {len(total_errs)} 个问题'} ===")
    sys.exit(1 if total_errs else 0)


if __name__ == "__main__":
    main()
