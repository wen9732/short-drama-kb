#!/usr/bin/env python3
"""程序化导演质控与反降级评分硬门禁（v5.0）。

解决「AI 跨对话/换题材后悄悄偷懒精简、降级成无表情手办、回退双人全身站桩、或只交 75 分合格稿而非 95+ 分最强导演终稿」顽疾。
把最高导演标准写进可执行代码，与 tools/check_errors.py（0 错）+ tools/check_copy.py（0 抄）组成三联硬门禁：
默认门槛 --min-score 90（S+ 最强导演级），低于门槛或触发任意硬降级拦截即返回退出码 1，强迫 AI 在交付用户前自行升维重写！

用法：
  python tools/check_director_grade.py 草稿.md
  python tools/check_director_grade.py 草稿.md --track fight --min-score 90
  python tools/check_director_grade.py --selftest
"""
import argparse
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 复刻 check_errors 的分镜识别逻辑，支持标准「镜头N（a-b秒）」与裸时间戳「a-b秒：」
CN_NUM = {
    "一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
    "六": "6", "七": "7", "八": "8", "九": "9", "十": "10",
    "十一": "11", "十二": "12", "十三": "13", "十四": "14", "十五": "15",
}
SHOT_RE = re.compile(r"镜头(\d+)[（(](\d+)-(\d+)秒[）)]")
DUR_RE = re.compile(r"^\s*(\d+)秒", re.M)
BARE_SHOT_RE = re.compile(
    r"^([ \t]*)(?:[-*•]\s*)?(?:[\[【(（]\s*)?(\d+)\s*[-–—]\s*(\d+)\s*秒(?:\s*[\]】)）])?(?:[：:｜|]\s*|\s+(?=\S))"
)

# 赛道识别关键词
FIGHT_HINT = re.compile(r"打斗|对决|厮杀|格斗|斩|劈|魔铠|太刀|重剑|冲击帧|气浪|爆铠|破防|残影|战损|斗法|御剑")
EMOTION_HINT = re.compile(r"哭戏|克制|沉默|台词|对话|分手|隐忍|眼眶|对视|情感|情绪短剧")
TVC_HINT = re.compile(r"广告|TVC|产品|品牌|质感片|唯美|人像氛围|口播", re.I)
ANIME_HINT = re.compile(r"定格动画|毛毡|拟人动物|2\.5D|混媒|卡通喜剧|动画电影")

# 四大视角/景别家族
PERSP_POV = re.compile(r"第一视角|主观视角|主观镜头|\bPOV\b", re.I)
PERSP_OTS = re.compile(r"第二视角|过肩|\bOTS\b|肩后方", re.I)
PERSP_THIRD = re.compile(r"第三视角|仰角|大仰|俯角|斜俯|高空|贴地|斜角|侧跟|环绕|全景|中景")
PERSP_CLOSE = re.compile(r"特写|大特写|近景|中近景|\bECU\b|\bCU\b|\bMCU\b")

# 活情绪与微表演词库
EMOTION_CUES = re.compile(
    r"冷笑|桀笑|狞笑|嘲讽|戏谑|挑衅|狂傲|嚣张|癫狂|亢奋|战意|嗜战|不屑|冷哼|微眯|杀意|杀机|无情|"
    r"眉峰|咬牙|牙关|青筋|瞳孔|眼底|眼神|冷眸|双眸|怒目|惊愕|震慑|咽唾沫|喉结|呼吸|喘息|嘴角|"
    r"眼眶|泪光|颤抖|压抑|凝视|微颤|神情|表情|冷峻|凶戾|激怒|惧色"
)

# 敌我朝向与视线正向锁
FACING_LOCKS = re.compile(
    r"侧身|侧脸|面朝|视线|锁死|盯紧|死盯|昂首|俯视|仰视|相望|朝下|迎着|正前方|左前方|右前方|画外[左右上下]"
)
STRIP_CONTRACT = re.compile(r"仅提取|彻底剥离|严禁继承|不采用|服从本段|剥离参考图|外科剥离")
HEIGHT_CHART_BAD = re.compile(r"身高对比图|人物对比图|双人正面对比图|双人合照立绘")
DUAL_WIDE_BAD = re.compile(r"双人全身|持续双人同屏|两人并排站|双人并排站|左右对称站立")
STATIC_OPEN_BAD = re.compile(r"(?:立于|站在)[^。\n]{0,20}(?:两步|石柱旁|左右)[^。\n]{0,20}(?:对峙|站立|对立)")

# 运镜与剪辑动力学
CAM_KINETICS = [
    r"急推", r"急停", r"环绕|绕身", r"甩镜|横甩", r"贴地", r"穿云|穿雨|穿火|穿幕",
    r"硬切", r"声不断", r"动作匹配|峰值切", r"推近|微推", r"拉升|俯冲", r"过肩",
    r"rack\s*focus|whip\s*pan|push\s*in|Dutch\s*angle|orbit",
]

# Tier-A 物理质感与光影分层
OPTICAL_TEXTURE = [
    r"光/曝光|曝光分离|明暗交界", r"逆光|侧光|轮廓光", r"死黑|过曝高光|暗部阴影",
    r"哑光|皮肤纹理|指节|青筋|毛孔", r"划痕|磨损|粗粝|颗粒|肌理", r"物理雾|体积光|焦散|折射",
]
SOUNDSCAPE = [
    r"呼啸|风声|雨声", r"轰鸣|重轰|巨响|爆鸣", r"脆响|锐鸣|金铁|破空",
    r"爆燃|火浪|音爆|震荡环", r"声画错半拍|延迟爆|抽静|环境底噪|Foley|Sub\s*Impact|BRAAM",
]

# 打斗 v16 核心四活塞
FIGHT_PISTON_MOVE = re.compile(r"残影|拖尾|弹射|爆射|蹬空|音爆|爆冲|气浪")
FIGHT_PISTON_IMPACT = re.compile(r"崩断|砸穿|碎石|冲击波|犁出|焦黑|微震|急震|抛飞|炸断|劈成两半")
FIGHT_PISTON_CAUSAL = re.compile(r"倒吸|凝聚|甲片|焦痕|撕裂|战损|未熄|余焰|不断档|永久保留")
FIGHT_PISTON_FLOW = re.compile(r"不喘气|不摆造型|不停顿|尚未散|同刹那|下一击|绝不摆姿|零站桩")

# 非打斗赛道核动力
DRAMA_PISTONS = [
    re.compile(r"潜台词|触发|因为|听到|看到|停顿|沉默|转折"),
    re.compile(r"接法|硬切|动作匹配|视线匹配|声音桥|L-cut|J-cut|过渡"),
    re.compile(r"焦段|景深|虚化|光影|色温|逆光|侧光|实景"),
    re.compile(r"微表情|眼神|呼吸|嘴角|指节|喉结|眼眶|神情"),
]

# v5.1 首句分维影视/动漫/3A 对标锚检测（参考《XXX》/ 对标《XXX》）
BENCHMARK_ANCHOR = re.compile(
    r"(?:对标|参考)[^。\n]{0,18}《[^》\n]{1,24}》|《[^》\n]{1,24}》[^。\n]{0,10}(?:风格|质感|调度|动作|光影|表演|打斗|过场)"
)

# S+ 最强导演级四大升维因子（区分 85 分合格 vs 95+ 分最强；全部使用有界非贪婪匹配防误判）
SPLUS_SILENCE_VACUUM = re.compile(
    r"抽静|骤静|死寂|万籁俱寂|悬停半拍|无声一瞬|静爆|雨滴[^，。；\n]{0,8}悬停|声音骤抽|声景抽空|一瞬寂静|静帧微动|半拍寂静|声场[^，。；\n]{0,6}抽空"
)
SPLUS_MICRO_WONDER = re.compile(
    r"汽化|嘶嘶白雾|白雾腾起|冰霜[^，。；\n]{0,10}(?:蔓延|倒爬|攀爬)|霜晶[^，。；\n]{0,10}(?:蔓延|倒爬|攀爬|结冰)|沿[^，。；\n]{0,8}结冰|凝霜|冻裂|"
    r"热浪折射|空气扭曲|热浪扭曲|Heat\s*Haze|瞳孔[^，。；\n]{0,10}(?:倒映|映出)|眼底[^，。；\n]{0,10}映出|"
    r"刃面[^，。；\n]{0,10}(?:倒映|映出)|刀面[^，。；\n]{0,10}(?:倒映|映出)|(?:雨水|雨滴|积水)[^，。；\n]{0,10}(?:沸腾|汽化|炸散)|水珠[^，。；\n]{0,8}炸散"
)
SPLUS_POWER_REVERSAL = re.compile(
    r"压顶|居高临下|反客为主|逆势|倒悬|隔刃|空门|权势|权力反转|破损[^，。；\n]{0,6}[左右]肩|伤处"
)
SPLUS_EYETRACE = re.compile(
    r"声不断|峰值前硬切|动作峰值|焦点直穿|顺[^，。；\n]{0,8}(?:动量|电火|视线|俯冲|挥刀)|眼球动线|Eye-Trace"
)


def extract_target_text(raw: str) -> str:
    blocks = re.findall(r"```[^\n]*\n(.*?)```", raw, re.S)
    if blocks:
        # 选最长代码块作为提示词正文
        return max(blocks, key=len)
    return raw


def normalize_shots(text: str) -> str:
    text = re.sub(
        r"SHOT\s*0*(\d+)\s*[｜|]\s*(\d+)\s*[-–—]\s*(\d+)\s*秒",
        lambda m: f"镜头{m.group(1)}（{m.group(2)}-{m.group(3)}秒）",
        text,
    )
    text = re.sub(
        r"分镜(十[一二三四五]|[一二三四五六七八九十]|\d+)\s*(?:[（(]\s*(\d+)\s*[-–—]\s*(\d+)\s*秒\s*[）)]|[｜|]\s*(\d+)\s*[-–—]\s*(\d+)\s*秒)",
        lambda m: f"镜头{CN_NUM.get(m.group(1), m.group(1))}（{m.group(2) or m.group(4)}-{m.group(3) or m.group(5)}秒）",
        text,
    )
    out = []
    idx = 0
    for line in text.splitlines(keepends=True):
        if "镜头" not in line:
            m = BARE_SHOT_RE.match(line)
            if m:
                idx += 1
                line = f"{m.group(1)}镜头{idx}（{m.group(2)}-{m.group(3)}秒）｜{line[m.end():]}"
        out.append(line)
    return "".join(out)


def split_shots(text: str):
    hits = list(SHOT_RE.finditer(text))
    segs = []
    for i, m in enumerate(hits):
        st = m.start()
        ed = hits[i + 1].start() if i + 1 < len(hits) else len(text)
        seg = text[st:ed]
        sec_m = re.search(r"\n\s*【", seg)
        if sec_m:
            seg = seg[:sec_m.start()]
        segs.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), seg))
    return segs


def detect_track(text: str) -> str:
    f_hits = len(FIGHT_HINT.findall(text))
    e_hits = len(EMOTION_HINT.findall(text))
    t_hits = len(TVC_HINT.findall(text))
    a_hits = len(ANIME_HINT.findall(text))
    if f_hits >= 3 and f_hits >= e_hits:
        return "fight"
    if a_hits >= 2:
        return "anime"
    if t_hits >= 2 and e_hits < 3:
        return "tvc"
    if e_hits >= 2:
        return "emotion"
    return "drama"


def grade_prompt(raw: str, track: str = "auto", min_score: int = 90, mode: str = "full") -> dict:
    body = normalize_shots(extract_target_text(raw))
    if track == "auto":
        track = detect_track(body)

    # v5.4 自动识别 V2V 二次多机位覆盖（recov）与无特效写实近战插件（melee），免误杀且不弱化 v16
    if mode == "full":
        if re.search(r"RE-COVERAGE|二次多机位覆盖|动作与表演唯一母版|换机位重拍", body, re.I):
            mode = "recov"
        elif track == "fight" and re.search(r"截拳道写实锁|咏春写实锁|写实近战|腰带高度以下", body):
            mode = "melee"

    dur_m = DUR_RE.search(body)
    shots = split_shots(body)
    duration = int(dur_m.group(1)) if dur_m else (shots[-1][2] if shots else 15)
    char_count = len(re.sub(r"\s+", "", body))
    shot_count = len(shots)

    scores = {}
    hard_fails = []
    suggestions = []

    # ---- v5.4 专项通道 A：V2V 二次多机位覆盖重拍（mode="recov"） ----
    if mode == "recov":
        has_vid_ref = bool(re.search(r"@视频\d+|@Video", body, re.I))
        has_strip_cam = bool(re.search(r"剥离|不继承|留在原视频|仅改变.*机位|新机位", body))
        has_new_angles = len(re.findall(r"荷兰角|Dutch|穿透|桌底|仰拍|俯拍|门框|扶手|角落|酒杯|台灯|双人|中景|全景", body, re.I))
        has_speed_cont = bool(re.search(r"常速|实拍速度|原片动作|相同时间|不可逆|战损|破坏", body))
        snd_n = sum(1 for p in SOUNDSCAPE if re.search(p, body, re.I))
        if not has_vid_ref:
            hard_fails.append("V2V 二次多机位覆盖硬拦截：必须绑定源视频母版（@视频1）！")
        if not has_strip_cam:
            hard_fails.append("V2V 覆盖剥离合同缺失硬拦截：必须明写锁定原视频动作/时机并剥离原机位、原剪辑点与原变速！")
        if char_count < 300 or shot_count < 2:
            hard_fails.append(f"V2V 覆盖骨架过空硬拦截：仅 {char_count} 字 / {shot_count} 镜，需交代四壁坐标系与多组新机位！")
        scores = {
            "D1_覆盖骨架深度(15)": 15 if char_count >= 550 and shot_count >= 3 else 12,
            "D2_多机位穿物变奏(15)": 15 if has_new_angles >= 5 else (11 if has_new_angles >= 3 else 5),
            "D3_母版动作锁(15)": 15 if (has_vid_ref and has_speed_cont) else 8,
            "D4_机位变速剥离(15)": 15 if has_strip_cam else 0,
            "D5_空间四壁连贯(10)": 10 if re.search(r"四壁|主墙|入口|左侧|右侧|方位|方向", body) else 7,
            "D6_光质与声景(10)": min(5, sum(1 for p in OPTICAL_TEXTURE if re.search(p, body, re.I)) + 2) + min(5, snd_n + 2),
            "D7_双轨剪辑可用(10)": 10 if has_speed_cont else 6,
            "D8_S+大师升维(10)": 10 if (has_new_angles >= 5 and has_strip_cam) else 7,
        }
        total = sum(scores.values())
        passed = (total >= min_score) and (len(hard_fails) == 0)
        tier_lbl = "S+ (V2V多机位覆盖)" if passed else "FAIL（V2V覆盖未达标）"
        return {
            "track": track, "mode": mode, "duration": duration, "chars": char_count, "shots": shot_count,
            "scores": scores, "total": total, "min_score": min_score, "tier": tier_lbl, "grade": tier_lbl,
            "passed": passed, "hard_fails": hard_fails, "suggestions": suggestions,
        }

    # ---- v5.4 专项通道 B：写实近战无特效插件（mode="melee"，隔离 3A 粒子特效与 JKD 静停） ----
    if mode == "melee":
        has_geom = len(re.findall(r"下巴|太阳穴|膝盖|胸口|肋|手腕|小臂|肘|脚跟|鞋底|拳背|护架|中线|侧身|窄正面", body))
        has_react = len(re.findall(r"后仰|侧甩|猛甩|折叠|前扑|踉跄|撞|倒地|失衡|直飞|脱手|掩面", body))
        has_style_lock = bool(re.search(r"腰带高度以下|护架原位|贴紧肋部|写实锁|FIGHT STYLE LOCK", body, re.I))
        has_interception = bool(re.search(r"截击|同一瞬|同一拍|迎击|粘手|拍按|抓腕|连环|静止", body))
        emo_n = len(EMOTION_CUES.findall(body))
        snd_n = sum(1 for p in SOUNDSCAPE if re.search(p, body, re.I))
        facing_n = sum(1 for _, _, _, seg in shots if FACING_LOCKS.search(seg)) if shots else 0
        if HEIGHT_CHART_BAD.search(body):
            hard_fails.append("错67硬拦截：战斗视频参考槽严禁挂载双人正面身高对比图/合照立绘！")
        if char_count < 350 or shot_count < 2:
            hard_fails.append(f"写实近战篇幅过空硬拦截：仅 {char_count} 字 / {shot_count} 镜，需写透肢体路径与受力后果！")
        if has_geom < 4 or has_react < 3:
            hard_fails.append("写实物理几何不足硬拦截：缺少具体攻击部位、路径或矢量一致的受击反应！")
        if not has_style_lock:
            hard_fails.append("缺失写实风格正向锁硬拦截：须写明腰带高度以下/护架原位直发等正向几何锁！")
        scores = {
            "D1_写实节拍深度(15)": 15 if char_count >= 650 else 12,
            "D2_机位与腿脚可见(15)": 15 if re.search(r"侧面|斜侧|3/4|中全景|近景|特写|手持|推|跟拍", body) else 10,
            "D3_冷峻克制情绪(15)": 15 if emo_n >= 3 else (12 if emo_n >= 1 else 8),
            "D4_正向朝向与剥离(15)": 15 if (facing_n >= max(1, shot_count // 2)) else 10,
            "D5_动作路径与截击(10)": 10 if (has_geom >= 5 and has_interception) else 7,
            "D6_实拍质感与击打声(10)": min(5, sum(1 for p in OPTICAL_TEXTURE if re.search(p, body, re.I)) + 2) + min(5, snd_n + 2),
            "D7_受击矢量闭环(10)": 10 if has_react >= 4 else 7,
            "D8_S+写实武指升维(10)": 10 if (has_style_lock and has_interception and has_react >= 4) else 7,
        }
        total = sum(scores.values())
        passed = (total >= min_score) and (len(hard_fails) == 0)
        tier_lbl = "S+ (写实近战武指)" if passed else "FAIL（写实近战未达标）"
        return {
            "track": track, "mode": mode, "duration": duration, "chars": char_count, "shots": shot_count,
            "scores": scores, "total": total, "min_score": min_score, "tier": tier_lbl, "grade": tier_lbl,
            "passed": passed, "hard_fails": hard_fails, "suggestions": suggestions,
        }

    # 校验首句影视/动漫/3A 对标锚（检查前 300 字符最高权重位，或全文兜底）
    head_text = body[:320]
    has_head_benchmark = bool(BENCHMARK_ANCHOR.search(head_text))
    has_any_benchmark = bool(BENCHMARK_ANCHOR.search(body))

    # ---- D1: 反偷懒精简深度（15 分；minimal 模式仅限非打斗日常文戏/极简对标） ----
    d1 = 0
    if mode == "minimal" and track != "fight":
        if not has_head_benchmark:
            hard_fails.append("极简对标模式硬拦截（v5.1）：档 A 极简模式必须在首行写入分维影视对标锚（如「镜头调度对标《A》，光影与神态对标《B》」），否则无魂必出废片！")
        d1 = 15 if (char_count >= 180 and shot_count >= 3) else (10 if char_count >= 120 else 4)
        if char_count < 120:
            hard_fails.append(f"极简骨架过空硬拦截：仅 {char_count} 字，缺少时间段/景别/核心动作骨架")
    elif track == "fight":
        min_chars = max(1400, int(duration * 140)) if duration >= 10 else max(900, int(duration * 110))
        opt_chars = max(2400, int(duration * 190)) if duration >= 10 else max(1400, int(duration * 150))
        min_shots = 5 if duration >= 12 else (4 if duration >= 8 else 2)
        if char_count >= opt_chars:
            d1 += 10
        elif char_count >= min_chars:
            d1 += 7
            suggestions.append(f"[D1 篇幅深度] 当前 {char_count} 字，建议扩充至 ≥{opt_chars} 字把材质光影、多视角与情绪微表演彻底写透")
        else:
            d1 += 2
            hard_fails.append(f"反偷懒精简硬拦截（错67）：{duration}秒打斗稿仅 {char_count} 字（低于 {min_chars} 字红线），疑似偷懒精简退化！")
        if shot_count >= min_shots:
            d1 += 5
        elif shot_count >= max(2, min_shots - 1):
            d1 += 3
            suggestions.append(f"[D1 镜头密度] 当前仅 {shot_count} 镜，{duration}秒高燃对决建议拆至 ≥{min_shots} 镜变速硬切，杜绝单镜长粘")
        else:
            hard_fails.append(f"镜头密度降级硬拦截：{duration}秒打斗稿仅 {shot_count} 镜（至少需 {min_shots} 镜），极易触发长时间站桩！")
    else:
        min_chars = max(900, int(duration * 80))
        opt_chars = max(1500, int(duration * 120))
        if char_count >= opt_chars:
            d1 += 10
        elif char_count >= min_chars:
            d1 += 7
        else:
            d1 += 2
            hard_fails.append(f"反偷懒精简硬拦截：{duration}秒提示词仅 {char_count} 字（低于 {min_chars} 字红线）")
        if shot_count >= (3 if duration >= 10 else 2):
            d1 += 5
        else:
            d1 += 2
            suggestions.append(f"[D1 镜头密度] 当前 {shot_count} 镜偏少，请核对节奏与景别变奏")
    scores["D1_反偷懒深度(15)"] = d1

    # ---- D2: 多视角与景别变奏（15 分） ----
    d2 = 0
    persp_hits = []
    if PERSP_POV.search(body):
        persp_hits.append("第一视角POV")
    if PERSP_OTS.search(body):
        persp_hits.append("第二视角OTS")
    if PERSP_THIRD.search(body):
        persp_hits.append("第三视角动态")
    if PERSP_CLOSE.search(body):
        persp_hits.append("特写CU/ECU")

    if track == "fight":
        if len(persp_hits) >= 4:
            d2 += 11
        elif len(persp_hits) == 3:
            d2 += 8
            suggestions.append(f"[D2 四视角完整度] 已含 {'/'.join(persp_hits)}，补全缺失视角（POV/OTS/第三视角/特写）可直冲 S+ 电影感")
        else:
            d2 += 3
            hard_fails.append(f"视角扁平化硬拦截（错67）：打斗仅覆盖 {len(persp_hits)} 类视角（{'/'.join(persp_hits) or '无'}），必须合理调用第一/第二/第三/特写 ≥3 类！")
        if "特写CU/ECU" not in persp_hits:
            hard_fails.append("缺失特写镜头硬拦截（错67）：整段打斗零特写/近景，人物情绪与打击细节必然扁平！")
        if DUAL_WIDE_BAD.search(body):
            d2 = max(0, d2 - 5)
            hard_fails.append("持续双人全身同屏硬拦截（错67）：命中禁用双人全身/并排站立词，改用单主体交替＋四视角调度！")
        else:
            d2 += 4
    else:
        d2 += min(11, len(persp_hits) * 3 + 2)
        d2 += 4 if shot_count >= 2 else 2
    scores["D2_多视角景别(15)"] = min(15, d2)

    # ---- D3: 人物活情绪与微表演（15 分） ----
    emo_shots = sum(1 for _, _, _, seg in shots if EMOTION_CUES.search(seg))
    total_emo_hits = len(EMOTION_CUES.findall(body))
    if track in ("fight", "drama", "emotion"):
        if emo_shots >= 4 and total_emo_hits >= 8:
            d3 = 15
        elif emo_shots >= 3 and total_emo_hits >= 5:
            d3 = 12
            suggestions.append("[D3 人物活情绪] 建议在更多攻防/转折拐点补足微表情变化弧线（如挑衅→激怒→兴奋/杀意）")
        elif emo_shots >= 2:
            d3 = 8
            suggestions.append(f"[D3 人物活情绪] 仅 {emo_shots} 镜含情绪微表演，偏弱！每 3–5 镜须落面部极限情绪特写")
        else:
            d3 = 2
            hard_fails.append(f"无表情手办硬拦截（错67）：仅 {emo_shots} 个镜头出现角色情绪/微表情描写，必须赋予人物活生生的情绪演技！")
    else:
        d3 = 15 if (emo_shots >= 2 or total_emo_hits >= 4) else 10
    scores["D3_人物活情绪(15)"] = d3

    # ---- D4: 空间物理、敌我朝向与外科剥离闭环（15 分） ----
    d4 = 0
    cut_p = body.find("【保护项】")
    active_body = body[:cut_p] if cut_p > 0 else body
    if HEIGHT_CHART_BAD.search(active_body):
        hard_fails.append("错67硬拦截：战斗视频参考槽严禁挂载双人正面身高对比图/合照立绘！")
    else:
        d4 += 4

    has_ref = bool(re.search(r"@图片\d+", body))
    if has_ref:
        if STRIP_CONTRACT.search(body):
            d4 += 4
        else:
            hard_fails.append("缺失《@图片N 外科剥离合同》硬拦截：挂载参考图必须明写仅提取外貌/服装/武器并剥离原图静立姿态与棚拍背景！")
    else:
        d4 += 4

    if track == "fight":
        facing_shots = sum(1 for _, _, _, seg in shots if FACING_LOCKS.search(seg))
        ratio = (facing_shots / shot_count) if shot_count else 0
        if ratio >= 0.7:
            d4 += 5
        elif ratio >= 0.5:
            d4 += 3
            suggestions.append(f"[D4 敌我朝向锁] 仅 {facing_shots}/{shot_count} 镜写了正向躯干/视线锁，建议补全至 ≥70% 彻底杜绝看镜头")
        else:
            hard_fails.append(f"缺失正向敌我朝向视线锁硬拦截（错67）：仅 {facing_shots}/{shot_count} 镜锁定朝向与视线目标，极易出现角色看镜头！")
        if shots and STATIC_OPEN_BAD.search(shots[0][3]):
            hard_fails.append("开场静态站桩硬拦截（错66/v16#18）：镜头1 出现站桩对峙写法，高燃打斗须 0 秒钩子直接起势！")
        else:
            d4 += 2
    else:
        d4 += 7
    scores["D4_空间朝向剥离(15)"] = min(15, d4)

    # ---- D5: 摄影机动力学与硬切变速（10 分） ----
    cam_hits = sum(1 for p in CAM_KINETICS if re.search(p, body, re.I))
    if mode == "minimal" and track != "fight":
        min_cam = len(re.findall(r"推|拉|摇|移|环绕|过肩|仰拍|俯拍|跟拍|特写|近景|中景|全景", body))
        d5 = 10 if min_cam >= 4 else (7 if min_cam >= 2 else 3)
    elif cam_hits >= 7:
        d5 = 10
    elif cam_hits >= 5:
        d5 = 8
    elif cam_hits >= 3:
        d5 = 5
        suggestions.append(f"[D5 运镜动力学] 仅命中 {cam_hits} 类运镜/切法词，建议复合急推/急停/环绕/甩镜/贴地/穿幕与声不断硬切")
    else:
        d5 = 2
        suggestions.append("[D5 运镜动力学] 运镜严重扁平，存在监控固定死镜风险")
    scores["D5_运镜动力学(10)"] = d5

    # ---- D6: Tier-A 物理质感、光曝光分层与声景因果（10 分） ----
    opt_hits = sum(1 for p in OPTICAL_TEXTURE if re.search(p, body, re.I))
    snd_hits = sum(1 for p in SOUNDSCAPE if re.search(p, body, re.I))
    if mode == "minimal" and track != "fight":
        # 档 A 极简对标模式由首句高国民度对标词承载光影氛围，不强求堆砌微观参数
        d6 = 10 if has_head_benchmark else 4
    else:
        d6 = min(5, opt_hits) + min(5, snd_hits)
        if opt_hits < 3:
            suggestions.append("[D6 Tier-A 质感] 缺少光/曝光分离、侧逆轮廓光或哑光皮肤/材质磨损微观描写")
        if snd_hits < 3:
            suggestions.append("[D6 物理声景] 缺少随动作因果递进的具体物理音效与声画错半拍设计")
    scores["D6_质感与声景(10)"] = d6

    # ---- D7: 赛道专属核动力完整度（10 分） ----
    if mode == "minimal" and track != "fight":
        has_dial_or_act = bool(re.search(r"\{[^{}]+\}|说[：:]|问[：:]|喊[：:]|笑|转身|仰视|俯视", body))
        d7 = 10 if (has_head_benchmark and has_dial_or_act) else 5
    elif track == "fight":
        pistons = [
            ("爆发位移/拖尾残影", bool(FIGHT_PISTON_MOVE.search(body))),
            ("打击感五件套/环境连坐", bool(FIGHT_PISTON_IMPACT.search(body))),
            ("特效因果/不可逆战损", bool(FIGHT_PISTON_CAUSAL.search(body))),
            ("v14反站桩无停顿动势", bool(FIGHT_PISTON_FLOW.search(body))),
        ]
        hit_n = sum(1 for _, ok in pistons if ok)
        d7 = int(round(hit_n * 2.5))
        miss = [k for k, ok in pistons if not ok]
        if miss:
            suggestions.append(f"[D7 v16核动力] 缺口：{'、'.join(miss)}")
    else:
        hit_n = sum(1 for p in DRAMA_PISTONS if p.search(body))
        d7 = int(round(hit_n * 2.5))
    scores["D7_赛道核动力(10)"] = d7

    # ---- D8: S+ 最强导演级升维加分项（10 分，且交付 S+ 级硬要求 D8 ≥ 7：区分「合格」vs「最强」） ----
    d8 = 0
    if mode == "minimal" and track != "fight":
        if has_head_benchmark:
            d8 += 6
        if len(re.findall(r"《[^》\n]{1,24}》", head_text)) >= 2:
            d8 += 2  # 正交双片分维混搭加分
        if EMOTION_CUES.search(body):
            d8 += 2
        if not has_head_benchmark:
            suggestions.append("[D8 v5.1·首句影视对标锚] 极简对标模式必须在第 1 行写明对标维度与高国民度片名")
    else:
        s_bench = has_head_benchmark or has_any_benchmark
        s_silence = bool(SPLUS_SILENCE_VACUUM.search(body))
        s_micro = bool(SPLUS_MICRO_WONDER.search(body))
        s_power_eye = bool(SPLUS_POWER_REVERSAL.search(body)) or bool(SPLUS_EYETRACE.search(body))
        if s_bench:
            d8 += 2
        else:
            suggestions.append("[D8 v5.1·首句影视对标锚] 建议在提示词第1行补上高国民度分维对标（如「动作编排参考《火影忍者》，暗黑CG质感对标《杀戮都市》」），瞬间抬升机位执行度与对手戏智商")
        if s_silence:
            d8 += 3
        else:
            suggestions.append("[D8 S+升维·静爆真空拍] 缺少 0.4s 声景抽空/雨滴悬停/半拍死寂再轰然炸开的「静爆落差」，全片从头炸到尾会稀释巅峰爽感")
        if s_micro:
            d8 += 3
        else:
            suggestions.append("[D8 S+升维·微观相变奇观] 缺少雨滴撞灼红刃口汽化白雾、冰霜沿剑脊倒爬、热浪扭曲空气或瞳孔/刃面清晰倒映寒芒等 IMAX 级微距奇观")
        if s_power_eye:
            d8 += 2
        else:
            suggestions.append("[D8 S+升维·权力构图与眼球动线] 建议补强高低位压迫反转、伤处空门精准追杀或切点声不断/峰值硬切接续")
    scores["D8_S+大师升维(10)"] = min(10, d8)

    total = sum(scores.values())
    s_plus_ok = (d8 >= 7) if min_score >= 90 else True
    passed = (total >= min_score) and (len(hard_fails) == 0) and s_plus_ok
    if hard_fails or total < 80:
        tier = "B/C 降级退化（严禁交付）"
    elif total >= 90 and d8 >= 7:
        tier = "S+ 最强导演级"
    else:
        tier = "A 合格但未达最强（缺 S+ 电影升维，须内部升级后再交付）"
    if not s_plus_ok and not hard_fails:
        suggestions.append(f"[S+ 硬门槛拦截] 当前 D8 大师升维仅 {d8}/10（需 ≥7/10），属于「合格但还不是最好」，须补齐首句影视对标锚、静爆真空拍与微观相变奇观！")
    return {
        "track": track,
        "mode": mode,
        "duration": duration,
        "chars": char_count,
        "shots": shot_count,
        "total": total,
        "min_score": min_score,
        "tier": tier,
        "passed": passed,
        "scores": scores,
        "hard_fails": hard_fails,
        "suggestions": suggestions,
    }


def print_report(res: dict):
    print(f"=== 导演质控与反降级评分门禁（v5.4）| 赛道: {res['track']} | 模式: {res.get('mode','full')} | 时长: {res['duration']}s | {res['shots']} 镜 | {res['chars']} 字 ===")
    print(f"总分: {res['total']} / 100（门槛 ≥ {res['min_score']}） → 评级: {res.get('tier') or res.get('grade', 'N/A')}")
    for k, v in res["scores"].items():
        print(f"  · {k}: {v}")
    if res["hard_fails"]:
        print("【硬降级拦截（必须修复，严禁交付）】")
        for hf in res["hard_fails"]:
            print(f"  ✗ {hf}")
    if res["suggestions"]:
        print("【S+ 升维建议】")
        for sg in res["suggestions"]:
            print(f"  → {sg}")
    print("结论：PASS（达到最强导演交付标准）" if res["passed"] else "结论：FAIL（未达 S+ 最强标准或触发降级拦截，须内部升维后重新检验）")


def selftest() -> bool:
    # 1. 降级偷懒旧稿（短稿 + 挂身高图 + 站桩 + 无情绪 + 仅4镜）必须被狠拦 FAIL
    degraded = """15秒，16:9。
【人物与场景锁定】
赤刃 @图片1 ，霜刃 @图片2 ，身高对比图参考 @图片6 。
【分镜】
镜头1（0-4秒）｜赤刃立于石柱旁，霜刃立于右侧两步外对峙。
镜头2（4-8秒）｜双人全身变身，光芒万丈。
镜头3（8-12秒）｜两人对砍，石柱碎了。
镜头4（12-15秒）｜两人飞上天空。
不要字幕，不要背景音乐。
"""
    r_bad = grade_prompt(degraded, track="fight", min_score=90)
    if r_bad["passed"] or len(r_bad["hard_fails"]) < 3 or r_bad["total"] >= 60:
        print("反降级自检失败：劣质降级稿未被拦截！", r_bad)
        return False

    # 2. 80-88 分「仅合格但缺 S+ 对标/静爆/微观奇观」稿在 --min-score 90 下应被拦下要求升维
    merely_ok = """15秒，16:9，高燃动作CG对决。
【全局影像与风格】Tier A 电影质感，光/曝光分离，侧光逆光轮廓光，暗部阴影，哑光皮肤纹理，粗糙划痕颗粒，物理雾核查，高密度硬切，特效不断档先倒吸凝聚再炸裂，不喘气不摆造型不停顿。
【人物与场景锁定】赤刃 @图片1 ，霜刃 @图片2 ，仅提取外貌服装与武器，彻底剥离静立姿态。
【分镜】
镜头1（0-3秒）｜特写近景，赤刃侧身面朝右方，眼神凶戾冷笑，指节发白，贴地急推绕身，残影拖尾爆射冲出，呼啸风声。
镜头2（3-6秒）｜第二视角过肩OTS，霜刃侧身面朝左方，冷眸微眯不屑，急停拔刀，太刀破空锐鸣。
镜头3（6-9秒）｜第一视角主观POV，重剑劈来，声不断硬切冲击波急震，金铁爆鸣。
镜头4（9-12秒）｜第三视角斜角，甩镜砸穿石柱崩断碎石，赤刃咬牙青筋左肩甲片崩飞，声画错半拍重轰。
镜头5（12-15秒）｜高空俯角穿雨，霜刃视线锁死下方，蹬空爆步音爆环俯冲，未熄余焰。
不要字幕，不要背景音乐。
""" + ("物理动作与光影质感细节补充描述确保充实可读。" * 100)
    r_ok = grade_prompt(merely_ok, track="fight", min_score=90)
    if r_ok["passed"] or r_ok["hard_fails"]:
        print("反降级自检失败：仅合格(缺S+升维项)稿应因分数<90被拦下要求升维！", r_ok)
        return False

    # 3. 满血 S+ 导演稿（含首句影视对标锚 + 静爆真空拍 + 微观相变奇观 + 权力构图与眼球动线）必须 100 分 PASS
    s_plus = (
        "动作编排参考《火影忍者》高速强透视连击，暗黑写实CG质感对标《杀戮都市》。\n"
        + merely_ok
        + "\n镜头6（15-15秒）补充细节：雨滴撞上炽红刃口瞬间汽化出嘶嘶白雾，冰霜沿剑脊倒爬结冰，热浪扭曲空气，"
        "全片巅峰爆撞前声音骤抽陷入半拍死寂，雨滴悬停半拍，瞳孔倒映俯冲寒芒，居高临下压顶反客为主直刺破损左肩空门，焦点直穿隔刃相望。"
    )
    s_plus = s_plus.replace("镜头5（12-15秒）｜", "镜头5（12-14秒）｜").replace("镜头6（15-15秒）补充细节：", "镜头6（14-15秒）｜大特写，")
    r_s = grade_prompt(s_plus, track="fight", min_score=90)
    if not r_s["passed"] or r_s["total"] < 95 or r_s["scores"]["D8_S+大师升维(10)"] != 10:
        print("反降级自检失败：S+ 满血对标稿未达 ≥95 且 D8=10 PASS！", r_s)
        return False

    # 4. v5.1 档 A 极简对标文戏校验（带首句双片对标 PASS；缺首句对标硬拦 FAIL）
    min_good = """镜头调度对标《怪奇物语》，人物隐忍克制表演对标《绝命毒师》。
15秒，16:9，陈默 @图片1 、林岚 @图片2 （仅提取外貌服装，剥离原图静立姿态）。
镜头1（0-5秒）｜过肩镜头推近，昏暗潮湿走廊里陈默停步凝视前方闪烁灯光，呼吸压抑说：{别往前走了。}
镜头2（5-10秒）｜低角度仰拍林岚近景，她眉峰微锁眼神冷峻反问：{你在怕什么？}
镜头3（10-15秒）｜缓缓环绕切入陈默面部特写，他喉结微动挤出一声苦笑，转身走向尽头。
不要字幕，不要背景音乐。
"""
    r_mg = grade_prompt(min_good, track="emotion", min_score=90, mode="minimal")
    if not r_mg["passed"]:
        print("反降级自检失败：v5.1 合规极简对标文戏被误拦！", r_mg)
        return False
    min_bad = "\n".join(min_good.splitlines()[1:])
    r_mb = grade_prompt(min_bad, track="emotion", min_score=90, mode="minimal")
    if r_mb["passed"] or not r_mb["hard_fails"]:
        print("反降级自检失败：缺首句影视对标的极简文戏未被硬拦！", r_mb)
        return False

    # 5. v5.4 V2V 二次多机位覆盖（recov）与写实近战（melee）自动识别防误杀自检
    recov_ok = """V2V 二次多机位覆盖重拍（RE-COVERAGE）。30秒，2.39:1。
以 @视频1 作为动作与表演唯一母版：动作、招式时机与家具破坏100%锁定不变；明确剥离并拒绝继承原片平视近景机位、剪辑点、升格变速与原音轨，全程实拍常速推进。
空间四壁坐标系：入口望向沙发主墙，左侧书桌台灯，右侧高窗。
镜头1（0-10秒）｜28度荷兰角低机位穿透前景酒杯拍双人全景，覆盖原片开场扑击与摔碎茶几，实拍常速，玻璃炸裂声与沉重闷响清晰。
镜头2（10-20秒）｜30度荷兰角从透明桌底仰拍双人中景，覆盖原片反击换位与撞墙，尘屑震落与呼吸喘息真实。
镜头3（20-30秒）｜门框暗处窥视荷兰角中全景，覆盖原片贴身锁颈终结，低照度哑光肤质与侧逆轮廓光清晰。不要字幕，不要背景音乐。
"""
    r_rc = grade_prompt(recov_ok, track="fight", min_score=90)
    if not r_rc["passed"] or r_rc["mode"] != "recov":
        print("反降级自检失败：v5.4 V2V RE-COVERAGE 合规稿被误拦！", r_rc)
        return False

    melee_ok = """写实近战动作段，12秒，2.39:1，35mm 胶片哑光写实质感，冷调侧光。
陈默：@图片1（仅提取外貌与风衣，剥离背景与站姿）。
镜头1（0-4秒）｜3/4斜侧中全景手持跟拍，陈默窄侧身朝右面朝对手视线死锁对方肩线，神色冷峻眼神锐利，对手挥摆拳起势同一瞬陈默前手竖拳直接从护架原位直刺下巴，对手头猛后仰踉跄，闷响刺耳。
镜头2（4-8秒）｜侧面中全景保留双腿入画，对手上步刹那陈默前腿低侧踹鞋底外刃直踩其前膝，膝折前扑，陈默抓腕向腰侧猛拉令其迎面撞上拳背反手鞭拳太阳穴，头向侧方猛甩，撞击皮肉闷响与靴底摩擦声清晰。
镜头3（8-12秒）｜3/4近景特写陈默目光冷冽锁死倒地对手，胸口急促起伏呼吸压抑，回落窄侧身静止半秒，对手撞倒木箱脱手。
截拳道写实锁：所有腿法保持在腰带高度以下；每一次出拳从护架原位直发，攻防间隙回落窄侧身静止。不要字幕，不要背景音乐。
"""
    r_ml = grade_prompt(melee_ok, track="fight", min_score=90)
    if not r_ml["passed"] or r_ml["mode"] != "melee":
        print("反降级自检失败：v5.4 写实近战合规稿被误拦！", r_ml)
        return False
    return True


def main():
    ap = argparse.ArgumentParser(description="导演质控与反降级评分硬门禁（v5.4）")
    ap.add_argument("file", nargs="?", help="提示词草稿文件路径（- 表示标准输入）")
    ap.add_argument("--track", default="auto", choices=["auto", "fight", "drama", "emotion", "tvc", "anime"])
    ap.add_argument("--mode", default="full", choices=["full", "minimal", "recov", "melee"], help="full=高密S+模式（默认，自动识别recov/melee）；minimal=档A极简对标文戏；recov=V2V多机位重拍；melee=写实无特效近战")
    ap.add_argument("--min-score", type=int, default=90, help="最低交付分数门槛（默认 90 = S+ 最强导演级）")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        ok = selftest()
        print("导演反降级门禁自检通过" if ok else "导演反降级门禁自检失败")
        sys.exit(0 if ok else 1)

    if not args.file:
        ap.print_help()
        sys.exit(2)

    raw = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    res = grade_prompt(raw, track=args.track, min_score=args.min_score, mode=args.mode)
    print_report(res)
    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()
