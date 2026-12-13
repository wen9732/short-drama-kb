#!/usr/bin/env python3
"""验错：按错误库，把剧本或提示词草稿里能机器查出来的错误一次查完。

错误库（工位/_共用/错误库.md）是错题本；这个脚本把其中能靠文字规律发现的几类做成自动检查，
查不了的（信息越界、改写前提、巧合等）在报告末尾列成人工核对清单。

用法：
  python3 tools/check_errors.py 草稿.md                    # 查提示词或剧本草稿
  python3 tools/check_errors.py 草稿.md --script 剧本.md    # 再逐句核对：剧本台词有没有漏、改、加、顺序乱
  python3 tools/check_errors.py --selftest                  # 自检（check_kb.py 会调用）

查什么（括号里是错误库编号）：
  台词核对   剧本台词在草稿的 {} 里有没有漏掉、改动、多出、顺序颠倒（错01、错27、错28）
  人名符号   用 <名字> 包人名（错20）
  装饰拟声   "唰地""砰地"这类拟声，"像……一样"这类比喻（错25）
  机械表演   "视线先动、头随后、肩最后"这类固定顺序（错21）
  空反应镜   没有台词的镜头堆了三个以上微表情部位，却写不出触发（错28）
  时间戳     镜头时间不连续、和段落总时长对不上；有台词的镜头不足 2 秒
  保护项     代码块里缺"不要字幕""不要背景音乐"
  参考编号   同一个 @图片N 在一段里绑定了两次，或编号跳号（错20）
  只写本段   代码块里出现"下一段""下一组""下一幕"（v3.11 起只写本段画面）
  人物锁定   镜头里出现的人物本段没有锁定参考图；锁定里写了"全程、始终、一直"这类绝对状态时，提醒核对镜头有没有违反

自审（交付前必跑）：
  python3 tools/check_errors.py 草稿 --script 剧本 --review
  在上面的检查之外，再列出"逐段连贯表"（每段的站位、第一个镜头、落点），
  并打印自审清单。按清单逐条过一遍，回复用户时附一行"自审：查了什么，改了什么"。

结果分"错误"（必须改）和"提醒"（人工看一眼再决定）。有错误时退出码为 1。
"""
import difflib
import re
import sys

# ---------- 规则表（新错误能机器查的，在这里加一行） ----------

ONOMATOPOEIA = re.compile(r"[唰砰啪嗖哗咚嘭咣噗嗡]{1,2}[地的]|[“\"「][唰砰啪嗖哗咚嘭咣噗][！!]?[”\"」]")
SIMILE = re.compile(r"像[^，。；、\n]{1,15}一样|仿佛|宛如|如同[^，。；\n]{1,10}般|[^，。\n]{1,8}似的")
TEMPLATE = re.compile(r"(眼|视线|眼睛)先动[^。\n]{0,8}头|头(部)?随后|肩(膀)?最后|先眼后头|眼先.{0,3}头后")
NAME_TAG = re.compile(r"<[一-鿿]{1,8}>")
CUES = ["眼睛", "视线", "眼神", "眼皮", "下眼睑", "眉", "鼻翼", "嘴角", "嘴唇", "喉咙", "喉结",
        "下颌", "下巴", "手指", "肩"]
TRIGGERS = re.compile(r"听到|听见|看到|看见|说完|话音|因为|为了|这时|刚才|被|才|听完|一听|随即|接着上一镜")
SHOT = re.compile(r"镜头(\d+)[（(](\d+)-(\d+)秒[）)]")
DUR = re.compile(r"^\s*(\d+)秒")
BIND = re.compile(r"@图片(\d+)")
LOCK = re.compile(r"^([\u4e00-\u9fff]{1,6})：@图片\d+", re.M)
NEXT = re.compile(r"下一段|下一组|下一幕|下一集")
PREV = re.compile(r"同上一段|上一段|上一组|前一段|前面几场|刚才那|区分开")
ABSOLUTE = re.compile(r"全程|始终|一直|从头到尾")
STAGE_WORDS = re.compile(r"节奏|特写|镜头|字幕|片尾|政策|动作|画面|切点|转场|定格|场景|情节|人物|备注|说明|边界|依据")
COMBAT_TRAPS = [
    (re.compile(r"黑白[一两三123]帧|[一两12]帧"), "微时长词（错33）：笼统写「黑白一帧/两帧」易拖成灰白褪色片；常规重击改用物理碰撞强光爆闪、音爆气浪环与材质碎裂"),
    (re.compile(r"冲击帧|Impact\s*Frame", re.I), "冲击帧画风适配提醒（E008/错33）：冲击帧不锁死，请人工审核当前画风是否适配——2D/水墨/风格化或明确需要爆点时写清高反差剪影一闪即逝；写实 PBR 画面若无风格铺垫易割裂成 2D 线稿，可优先改用物理强光爆闪与材质碎裂"),
    (re.compile(r"头下脚上|头朝下"), "倒立姿态词（错31）：「头下脚上/头朝下」易被字面画成滑稽倒挂木偶，改用「高点收腹拧腰、双手举剑过顶劈落」"),
    (re.compile(r"剑指|并指"), "抽象手势词（错33）：「剑指/并指」易生成胸前傻比划手势，改用「左掌向前猛推/握拳后拽」"),
    (re.compile(r"两个小点|几个像素"), "远景丢力量（错30）：重击与破坏写成「两个小点」会彻底丢失力量感与人物身份，改用「同框广角中全景随人物急跟」"),
    (re.compile(r"谁都不动|相抵[^。，\n]{0,6}不动"), "交手死冻词（错33）：交手中写「谁都不动/相抵不动」会导致两人在半空水平冻住1.5秒，改成碰撞后立刻弹开、滑退犁地或压穿楼板"),
    (re.compile(r"(?<![毫厘微纳])(?:[2-9](?:\.\d+)?|\d{2,}(?:\.\d+)?|1\.\d+|[两三四五六七八九十]+)\s*米(?![白灰黄黑红蓝绿褐素色粉面])"), "抽象米数距离（错40）：模型缺乏绝对米制标尺感，建议把精确米数改成可见身体/物件比例参照（如「相隔约两个身位」「隔着一张长桌」）"),
    (re.compile(r"(?:脚踹|脚踢|踹中|踢中)[^。，\n]{0,10}(?:符|纸|鹤|针|丸|铃)|(?:脚锋|鞋底|靴底)[^。，\n]{0,10}(?:炸开|喷出|射出|气浪|音爆|火焰|光束)|离脚[^。，\n]{0,4}射"), "肢体劫持小道具能量源（E011/错53）：脚踢仅限长刀刀柄等大体积刚体长兵，对轻小符纸/法器写「脚踹/脚锋炸开/离脚射出」极易吞掉道具、变成滑稽的鞋底喷火；改用手部清晰施法甩出大轮廓实体法器，并锁死双靴/肢体暗色不发光"),
    (re.compile(r"(?:飞剑|长剑|利剑)[^。，\n]{0,8}(?:悬停|悬锁|静止|插水|插地|围成圆环|星形)|(?:死死架在一起|双剑相抵)[^。，\n]{0,6}(?:角力|不动)"), "飞剑静帧/双剑死锁（E012/错54/错33）：飞剑写悬停、插水、围成圆环/星形会退化成静态日光灯管或米字星，双剑死架角力必触发半空死冻；改写成三层附魔物理构造＋统一单向高速动态模糊齐射，接触后立即弹开滑退或炸毁地形"),
    (re.compile(r"(?:正侧脸|正脸|转头)[^。，\n]{0,4}(?:面对镜头|面向镜头|直视镜头)|绝不直视镜头|不看镜头"), "破第四面墙视线陷阱（E012/错55）：正文写「面对镜头」或负向词「绝不直视镜头/不看镜头」反而易触发人物直盯镜头；一律改用正向「纯60度侧脸＋具体画外空间目标（如画左上方树梢/深渊）＋顺视线急摇切目标」"),
    (re.compile(r"0\.0[1-9]\s*[s秒]|0\.[1-5]\s*[s秒][^，。\n]{0,4}(?:抽帧|定格|延迟)|[✖×]\s*[2-9]|(?:水墨|能量体|流体)\s*\d{1,2}%|\bBloom\b", re.I), "伪精确宏规则污染（E012/错56）：模型无法帧级执行0.05s抽帧、材质百分比配比、✖N宏计数或Bloom参数，易拉成卡顿灰片并与负面词互殴；一律删净改用正面三层物理构造与可见材质相变直写"),
    (re.compile(r"(?:雷电|电浆|闪电)(?:光刃|刃阵)"), "能量剑变闪电图标提醒（E016/错64）：写「雷电光刃/电浆光刃」易被画成卡通折线闪电图标；须正向写死「修长笔直、双刃对称、剑尖锐利的半透明纯能量长剑轮廓＋垂落流光光帘」，电流仅作剑身表面附着细丝"),
    (re.compile(r"(?:天空|黑日|日环|云层)[^。\n]{0,16}(?:骤然|突然|瞬间)(?:被[^。\n]{0,8})?(?:染成|转为|变为)[^。\n]{0,6}[红暗血]"), "无因果天空骤然变色提醒（E016/错64）：若非Boss实体能量物理引爆环境，切勿让天空凭空变红又跳回灰天；保持统一风暴天色、靠武器与招式自发光映亮局部"),
    (re.compile(r"(?:双人|两人)同时(?:变身|觉醒|爆铠|展开|踏地|引爆)"), "双人同框同步变身/起势提醒（错66）：双人同时变身塞进同一中全景极易逼迫模型压成左右对称贴脸蹲马步（网游加载页感）并堵死后续挥砍空间；建议改用「单主体交替爆裂硬切」（A 单镜大仰角爆铠→硬切 B 单镜爆铠）"),
    (re.compile(r"(?:相隔|距离)[^。，\n]{0,6}(?:一臂|两步|两三步|半步)[^。\n]{0,45}(?:对峙|对立|站立|扛)"), "开场近距横版对峙提醒（错66）：开场相隔两步/一臂左右站立极易触发街霸式 90° 横版站桩，且下一镜若写全速冲刺会因距离不够被迫瞬移拉远切身；建议改用 Z 轴纵深过肩/高低位十步以上远距＋远程试探破局"),
    (re.compile(r"双人全身|持续双人同屏|两人并排站|双人并排站"), "双人全身同屏站桩风险提醒（错67）：打斗切忌持续双人全身同框或并排站立，极易退化为 5 秒海报站桩且诱发角色看镜头；改用单主体交替＋第一视角(POV)/第二视角(OTS)/第三视角(动态低仰高俯)/情绪特写(CU/ECU)精准调度"),
]

# 硬阻断级打斗致命 Bug（命中直接判「错误」，退出码 1，必须修改）
COMBAT_BLOCKERS = [
    (re.compile(r"(?:死死|紧紧)(?:咬合|压咬|架在一起|相抵)|(?:双兵|双刃|兵器|武器)[^。，\n]{0,10}(?:二次死撞|全力对冲|猛烈对冲|死拼对冲|死撞|对拼|僵持|死死压咬)|正面全速对撞|红蓝[^。，\n]{0,6}对冲|(?:不等|陷入|持续)僵持"), "长时双人武器咬合/对称对冲硬阻断（E016/错33）：此类近义表达极易诱发长达5–7秒的烂大街AI贴脸顶剑与空中对称对波；须改为半拍瞬时接触即刻单方破防震飞或错身削甲，严禁写咬合、僵持与对称对冲"),
    (re.compile(r"(?:减速|缓拉|停在|落于)[^。\n]{0,70}(?:对峙|遥遥锁定|遥立)"), "结尾减速停在对峙硬阻断（E016/错64）：写结尾减速停在对峙会令模型提前3–4秒停手变成死板静态站桩对峙；高燃动作段尾须直接切止在进攻、破防或毁灭冲击的未完动态峰值"),
]

HEIGHT_CHART_BLOCKER = re.compile(r"(?:身高对比图|人物对比图|双人正面对比图|双人合照立绘)")

COLLAPSE_PAT = re.compile(r"(?:石柱|巨柱|巨石|高塔|石桥|石拱|断柱|楼板)[^。\n]{0,28}(?:倒塌|倾塌|坍塌|砸向|崩塌)")
COLLAPSE_RUN_PAT = re.compile(r"奔跑|踏石|跃上|飞跃|连跳|冲刺")
COLLAPSE_BRIDGE_PAT = re.compile(r"甩镜|切至|给到|人物反应|惊觉|抬头|回身|看向|建立关系|威胁关系")
MULTI_CLASH_PAT = re.compile(r"硬架|硬碰|正面重劈|双兵[^。，\n]{0,6}撞|二次[^。，\n]{0,4}撞|全速对撞|全力对冲")
HEX_KV_POLLUTION = re.compile(r"#[0-9A-Fa-f]{6}\b|\b(?:palette|grain|saturation|contrast|color_temp)\s*=", re.I)
MULTISHOT_CONFLICT = re.compile(r"不要多镜头剪辑|不要切镜|不要生硬跳切|不要镜头切换")


def strip_code_names(s):
    return re.sub(r"`[^`\n]*`", "", s)


def norm(s):
    s = s.replace("‘", "\"").replace("’", "\"").replace("“", "\"").replace("”", "\"")
    return re.sub(r"\s+", "", s)


def bare(s):
    return re.sub(r"[\W_]+", "", s)


def script_lines(text):
    """剧本台词：优先取「」里的；没有「」就取"角色：台词"格式的行。"""
    quoted = re.findall(r"「([^」]+)」", text)
    # 去掉标题里的品牌词（例如 「不烧心」系列）：太短且没有标点的不算台词
    quoted = [q for q in quoted if len(q) > 4 or re.search(r"[，。？！…]", q)]
    if quoted:
        return quoted
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s*([一-鿿]{1,6})(?:（[^）]*）)?[：:]\s*(.+)$", line)
        if m and not STAGE_WORDS.search(m.group(1)):
            out.append(m.group(2).strip())
    return out


def code_blocks(text):
    return re.findall(r"```[^\n]*\n(.*?)```", text, re.S)


def shot_paragraphs(block):
    """把一个代码块切成镜头段：从「镜头N（」开始到下一个镜头或下一个【】段为止。"""
    parts = []
    idx = [m.start() for m in SHOT.finditer(block)]
    for i, st in enumerate(idx):
        end = idx[i + 1] if i + 1 < len(idx) else len(block)
        seg = block[st:end]
        cut = seg.find("【")
        if cut > 0:
            seg = seg[:cut]
        parts.append(seg)
    return parts


# ---------- 检查 ----------

CN_NUM = {
    "一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
    "六": "6", "七": "7", "八": "8", "九": "9", "十": "10",
    "十一": "11", "十二": "12", "十三": "13", "十四": "14", "十五": "15",
    "十六": "16", "十七": "17", "十八": "18", "十九": "19", "二十": "20",
}


BARE_SHOT_LINE = re.compile(
    r"^([ \t]*)(?:[-*•]\s*)?"
    r"(?:"
    r"(?:[\[【(（]\s*)?(\d+)\s*[-–—]\s*(\d+)\s*秒(?:\s*[\]】)）])?"
    r"|"
    r"[\[【]\s*(\d{1,2}):(\d{2})\s*[-–—]\s*(\d{1,2}):(\d{2})\s*[\]】]"
    r")"
    r"(?:[：:｜|]\s*|(?<=[\]】)）])\s*|\s+(?=\S))"
)
PROMPT_HINT = re.compile(r"@图片\d+|不要字幕|【(?:分镜|画面|时间轴|任务|保护项)】|\d+秒[，,]")


def unify_shots(text):
    """把「SHOT 01｜0–2秒」「分镜一（0-5秒）」「分镜十一｜0-5秒」及裸时间戳行「0-2秒：」「[00:00-00:02]」统一成「镜头N（0-5秒）」再查。"""
    text = re.sub(
        r"SHOT\s*0*(\d+)\s*[｜|]\s*(\d+)\s*[-–—]\s*(\d+)\s*秒",
        lambda m: f"镜头{m.group(1)}（{m.group(2)}-{m.group(3)}秒）",
        text,
    )
    text = re.sub(
        r"分镜(二十|十[一二三四五六七八九]|[一二三四五六七八九十]|\d+)\s*(?:[（(]\s*(\d+)\s*[-–—]\s*(\d+)\s*秒\s*[）)]|[｜|]\s*(\d+)\s*[-–—]\s*(\d+)\s*秒)",
        lambda m: f"镜头{CN_NUM.get(m.group(1), m.group(1))}（{m.group(2) or m.group(4)}-{m.group(3) or m.group(5)}秒）",
        text,
    )
    out = []
    bare_idx = 0
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith(("```", "#")):
            bare_idx = 0
            out.append(line)
            continue
        if "镜头" not in line:
            m = BARE_SHOT_LINE.match(line)
            if m:
                bare_idx += 1
                if m.group(2) is not None:
                    a, b = m.group(2), m.group(3)
                else:
                    a = str(int(m.group(4)) * 60 + int(m.group(5)))
                    b = str(int(m.group(6)) * 60 + int(m.group(7)))
                line = f"{m.group(1)}镜头{bare_idx}（{a}-{b}秒）｜{line[m.end():]}"
        out.append(line)
    return "".join(out)


def _check_combat_rules(active_text, tag, errors, notes):
    """独立动作硬阻断与陷阱扫描：无论带不带标准镜头号，都不放水。"""
    for pat, msg in COMBAT_BLOCKERS:
        for m in sorted(set(pat.findall(active_text))):
            errors.append(f"{tag} 出现「{m}」→ {msg}")
    for cm in COLLAPSE_PAT.finditer(active_text):
        tail = active_text[cm.end():cm.end() + 110]
        if COLLAPSE_RUN_PAT.search(tail) and not COLLAPSE_BRIDGE_PAT.search(tail):
            errors.append(f"{tag} 出现「{cm.group(0)}」后跳过「甩镜至人物建立威胁关系」直接奔跑/踏石（E016/错64）：大型物体倒塌后必须先甩镜落到人物与倒塌物同框建立站位危机关系，再开始躲避或借力反击")
    clashes = MULTI_CLASH_PAT.findall(active_text)
    if len(clashes) >= 3:
        errors.append(f"{tag} 单段内反复出现{len(clashes)}次正面武器硬碰/对撞词（{'、'.join(sorted(set(clashes)))}）→ 易逼迫模型中途停步重置姿态凑对砍并拖成长时AI对拼（E016/错33/错64），全段至多留1次极短瞬时接触立刻破防弹开")
    for pat, msg in COMBAT_TRAPS:
        for m in sorted(set(pat.findall(active_text))):
            notes.append(f"{tag} 出现「{m}」→ {msg}")


def check(draft, script=None):
    errors, notes = [], []
    draft = unify_shots(draft)
    body = strip_code_names(draft)
    blocks = code_blocks(draft) or [draft]

    # 台词核对
    if script is not None:
        want = script_lines(script)
        got = re.findall(r"\{([^{}]+)\}", draft)
        gn = [norm(g) for g in got]
        gb = [bare(g) for g in got]
        pos = []
        for w in want:
            n, b = norm(w), bare(w)
            if n in gn:
                pos.append(gn.index(n))
            elif b in gb:
                notes.append(f"台词只差标点（错28）：{w}")
                pos.append(gb.index(b))
            else:
                best = difflib.get_close_matches(n, gn, n=1, cutoff=0.6)
                if best:
                    errors.append(f"台词被改动（错01）：剧本「{w}」→ 草稿「{got[gn.index(best[0])]}」")
                    pos.append(gn.index(best[0]))
                else:
                    errors.append(f"台词漏了（错01、错28）：{w}")
        for g in got:
            if not any(bare(g) == bare(w) or difflib.SequenceMatcher(None, norm(g), norm(w)).ratio() >= 0.6
                       for w in want):
                notes.append(f"剧本里没有这句台词，是不是加的（错01）：{g}")
        if pos != sorted(pos):
            notes.append("台词顺序和剧本不一致（错27）：检查是不是有意调整的")

    # 人名符号
    for m in sorted(set(NAME_TAG.findall(body))):
        errors.append(f"用 <> 包人名（错20）：{m}，人名只在锁定段绑定一次，之后直接写名字")

    # 装饰拟声、比喻
    for m in sorted(set(x if isinstance(x, str) else x[0] for x in ONOMATOPOEIA.findall(body))):
        notes.append(f"拟声词（错25）：{m}，没有剧情功能就删")
    for m in sorted(set(SIMILE.findall(body)))[:10]:
        notes.append(f"比喻（错25）：{m}，不推动剧情、不帮生成就删")

    # 机械表演
    for m in TEMPLATE.finditer(body):
        errors.append(f"机械表演模板（错21）：「{m.group(0)}」，改写成真实因果")

    all_names = sorted({n for blk in blocks for n in LOCK.findall(blk)}, key=len, reverse=True)
    for bi, block in enumerate(blocks, 1):
        tag = f"第{bi}个代码块" if len(blocks) > 1 else "草稿"
        is_prompt = bool(SHOT.search(block))

        if is_prompt:
            # 只写本段
            for m in sorted(set(NEXT.findall(block))):
                errors.append(f"{tag} 提示词里写了「{m}」：只写本段画面，段与段怎么接写在设计表里（v3.11）")
            for m in sorted(set(PREV.findall(block))):
                notes.append(f"{tag} 提示词里写了「{m}」：模型看不到别段，需要的状态在本段写全（v3.14）")
            # 人物锁定
            cut_block_protect = block.find("【保护项】")
            block_active = block[:cut_block_protect] if cut_block_protect > 0 else block
            for hm in sorted(set(HEIGHT_CHART_BLOCKER.findall(block_active))):
                errors.append(f"{tag} 出现「{hm}」→ 战斗视频禁挂双人正面身高对比图硬阻断（错67）：正面双人身高对比图/合照会直接劫持视频开场为长达 5 秒的双人正面看镜头站桩海报；身高图仅用于前期静态生图，战斗视频参考槽务必移除并只保留单人图＋外科剥离合同")
            first = SHOT.search(block).start()
            shots_text = block[first:]
            cut_protect = shots_text.find("【保护项】")
            active_shots_text = shots_text[:cut_protect] if cut_protect > 0 else shots_text
            _check_combat_rules(active_shots_text, tag, errors, notes)
            locked = set(LOCK.findall(block))
            masked = shots_text
            for name in all_names:
                cnt = masked.count(name)
                masked = masked.replace(name, "＃")
                if cnt and name not in locked:
                    notes.append(f"{tag} 「{name}」在镜头里出现了{cnt}次，但本段没有锁定参考图：画面里有他就补上锁定，只是提到就忽略")
            for line in block.splitlines():
                if LOCK.match(line) and ABSOLUTE.search(line):
                    notes.append(f"{tag} 锁定里写了绝对状态「{line.strip()[:40]}」：核对本段每个镜头有没有违反，违反就改锁定，写清这一段的实际状态")
        else:
            # 兜底防放水：无标准分镜头的连续散文/一镜到底裸稿，照样执行动作硬阻断与陷阱扫描
            cut_protect = block.find("【保护项】")
            active_raw = block[:cut_protect] if cut_protect > 0 else block
            _check_combat_rules(active_raw, tag, errors, notes)
            if PROMPT_HINT.search(block):
                notes.append(f"{tag} 未识别到标准镜头时间戳（如「镜头1（0-2秒）」或「0-2秒：」）：已执行动作硬阻断扫描，但时间戳连续性未校验")

        # 空反应镜
        for seg in shot_paragraphs(block):
            if "{" in seg:
                continue
            hit = [c for c in CUES if c in seg]
            if len(hit) >= 3 and not TRIGGERS.search(seg):
                head = SHOT.search(seg).group(0)
                errors.append(f"{tag} {head} 是没有台词的反应镜，堆了{len(hit)}个部位（{'、'.join(hit)}），"
                              f"却没写触发（错28）：写清她因为什么、读出什么，是否符合人设；说不出来就删")

        if not is_prompt:
            continue

        # 时间戳
        shots = [(int(a), int(b), int(c)) for a, b, c in SHOT.findall(block)]
        prev = None
        for n, a, b in shots:
            if b <= a:
                errors.append(f"{tag} 镜头{n} 时间倒置：{a}-{b}秒")
            if prev is not None and a != prev:
                errors.append(f"{tag} 镜头{n} 没有接上一镜：上一镜到第{prev}秒，这一镜从第{a}秒开始")
            prev = b
        m = DUR.search(block)
        if m and shots and shots[-1][2] != int(m.group(1)):
            errors.append(f"{tag} 总时长写的是{m.group(1)}秒，镜头排到第{shots[-1][2]}秒")
        for seg in shot_paragraphs(block):
            sm = SHOT.search(seg)
            if "{" in seg and int(sm.group(3)) - int(sm.group(2)) < 2:
                notes.append(f"{tag} {sm.group(0)} 有台词但不足2秒，念不完")

        # 保护项
        if "不要字幕" not in block:
            errors.append(f"{tag} 缺保护项「不要字幕」")
        if not any(k in block for k in ("不要背景音乐", "不要背景配乐", "不要旋律配乐")):
            errors.append(f"{tag} 缺保护项「不要背景音乐」")
        # v4.8 反机器标签污染（#RRGGBB / palette=）与多镜头保护项自相矛盾
        for hm in sorted(set(HEX_KV_POLLUTION.findall(block))):
            errors.append(f"{tag} 出现机器标签/十六进制色值「{hm}」（反污染铁律）：Seedance 2.5 视频提示词严禁写 #RRGGBB 或 palette=/grain= 键值对，请译为自然语言光色与质感结果")
        if len(shots) >= 2:
            for cm in sorted(set(MULTISHOT_CONFLICT.findall(block))):
                errors.append(f"{tag} 包含 {len(shots)} 个分镜，但保护项/正文写了「{cm}」（自相矛盾）：多镜头提示词严禁写不要切镜/不要多镜头剪辑，否则模型会把多镜糊成扭曲单镜")

        # 参考编号
        nums = [int(x) for x in BIND.findall(block)]
        for x in sorted(set(nums)):
            if nums.count(x) > 1:
                notes.append(f"{tag} @图片{x} 出现了{nums.count(x)}次，人名只绑定一次（错20）")
        if nums and sorted(set(nums)) != list(range(1, max(nums) + 1)):
            notes.append(f"{tag} @图片编号跳号：{sorted(set(nums))}，按首次出场顺序从1连续编")

    return errors, notes


MANUAL = """自审清单（脚本查不了，逐条过；对照 工位/_共用/错误速查.md）：
  1. 用户这次说的每一点，逐条列出来打勾了吗？有没有顺手改了他没让改的？（错01、错02）
  2. 物件去向：每个人物、每件关键道具这一段在哪、什么状态，和上一段的落点对得上吗？现实里它还可能在那儿吗？（错05、错09）
  3. 人物状态：姿态、手里拿着什么、和谁在一起、情绪到哪一档，前后一致吗？情绪档位是用户定的，还是我加的？
  4. 空间：布局、楼层、左右站位、动线，和参考图一致吗？参考图里带着、但这一场不该有的东西，写明"画面里没有"了吗？
  5. 命名：同一个人物全文只有一个称呼吗？有没有和其他角色、道具、设定里的名字撞？
  6. 参考图：文字写的长相、服装、颜色，有没有和参考图打架？同一件道具的颜色、款式前后一致吗？
  7. 台词：每句只说这个人此刻知道的事吗？念出来像人话吗？我改动的台词向用户说明了吗？（错24、错27）
  8. 剧本之外我加的每个镜头：触发是什么、观众读出什么、合不合人设？（错28）
  9. 冷读：把每段提示词当成模型第一次看到的唯一一段，只靠这段文字，画面会不会生成错？"""


# ---------- 自审：逐段连贯表 ----------

def review(draft):
    """把每段的站位、第一个镜头、落点并排列出来，方便逐段核对连贯。"""
    draft = unify_shots(draft)
    heads = [(m.start(), m.group(1)) for m in re.finditer(r"^#{2,4}\s*(.+)$", draft, re.M)]
    out = ["逐段连贯表（上一段的落点 ↔ 这一段的站位和第一个镜头，逐行对照）："]
    for m in re.finditer(r"```[^\n]*\n(.*?)```", draft, re.S):
        block = m.group(1)
        if not SHOT.search(block):
            continue
        title = next((t for pos, t in reversed(heads) if pos < m.start()), "（无标题）")
        stand = re.search(r"站位：([^\n]*)", block)
        first = SHOT.search(block)
        first_line = block[first.start():].split("\n", 2)
        first_txt = (first_line[1] if len(first_line) > 1 else first_line[0])[:70]
        end = re.search(r"【结尾与转场】\n([^\n]*)", block)
        out.append(f"■ {title}")
        out.append(f"  站位：{(stand.group(1) if stand else '（没写）')[:90]}")
        out.append(f"  开头：{first_txt}")
        out.append(f"  落点：{(end.group(1) if end else '（没写）')[:90]}")
    return "\n".join(out)


# ---------- 自检 ----------

SELFTEST_SCRIPT = "甲：你好。\n乙：「这是剧本台词。」\n"
SELFTEST_DRAFT = """
```
6秒，9:16。
【分镜】
镜头1（0-2秒）｜说话：<小明>用中文说：{这是剧本台词。}他的耳朵唰地压平，像风一样。
镜头2（3-5秒）｜听者：她的眼睛往桌上瞟了一下，嘴角还在，喉咙动了一下。
镜头3（5-6秒）｜视线先动，头随后，肩最后。
保护项：不要字幕。
@图片1 @图片1 @图片3
```
"""


def selftest():
    errs, notes = check(SELFTEST_DRAFT, "乙：「这是剧本台词。」「这句被漏掉了。」")
    text = "\n".join(errs + notes)
    expect = ["台词漏了", "<小明>", "唰地", "比喻", "机械表演", "反应镜", "没有接上一镜",
              "缺保护项「不要背景音乐」", "@图片1 出现了2次", "跳号"]
    missing = [e for e in expect if e not in text]
    if missing:
        print("验错自检失败，没查出：", "、".join(missing))
        return False
    clean = """```
4秒，9:16。
镜头1（0-2秒）｜听到这句，她手停住，眼睛和嘴角都没动：{好。}
镜头2（2-4秒）｜空镜。
保护项：不要字幕，不要背景音乐。
@图片1 @图片2
```"""
    e2, _ = check(clean, "「好。」")
    if e2:
        print("验错自检失败，干净样例被误报：", e2)
        return False
    e4, n4 = check("```\n角色甲：@图片1，全程站着。\n镜头1（0-2秒）｜角色甲坐下，角色乙走过来，站位同上一段。下一段从屋里开始。\n不要字幕，不要背景音乐。\n```\n```\n角色乙：@图片1。\n镜头1（0-2秒）｜空镜。\n不要字幕，不要背景音乐。\n```")
    t4 = "\n".join(e4 + n4)
    for want in ("下一段", "上一段", "绝对状态", "「角色乙」在镜头里出现"):
        if want not in t4:
            print("验错自检失败，新检查没查出：", want)
            return False
    e3, _ = check("```\nSHOT 01｜0–2秒｜空镜。\nSHOT 02｜3–5秒｜说：{好。}\n不要字幕，不要背景音乐。\n```")
    if not any("没有接上一镜" in e for e in e3):
        print("验错自检失败，SHOT 写法的时间戳没查到")
        return False
    e5, _ = check("```\n分镜一（0-2秒）｜空镜。\n分镜二（3-5秒）｜说：{好。}\n不要字幕，不要背景音乐。\n```")
    if not any("没有接上一镜" in e for e in e5):
        print("验错自检失败，分镜一/二 写法的时间戳没查到")
        return False
    _, n6 = check("```\n4秒，16:9。\n分镜一（0-4秒）｜两人相距约四米对峙，米白墙面干净。\n不要字幕，不要背景音乐。\n```")
    if not any("抽象米数距离" in n and "四米" in n for n in n6):
        print("验错自检失败，抽象米数距离（错40）没查到")
        return False
    _, n7 = check("```\n4秒，16:9。\n分镜一（0-4秒）｜他凌空脚踹燃烧符卷，脚锋外侧炸开火焰气浪离脚右射。\n不要字幕，不要背景音乐。\n```")
    if not any("肢体劫持小道具能量源" in n for n in n7):
        print("验错自检失败，肢体劫持小道具能量源（E011/错53）没查到")
        return False
    _, n8 = check("```\n4秒，16:9。\n分镜一（0-4秒）｜八柄飞剑悬停围成圆环，她正侧脸面对镜头，触发0.05s抽帧与连续轻碰撞✖4、水墨50%与Bloom。\n不要字幕，不要背景音乐。\n```")
    t8 = "\n".join(n8)
    for want in ("飞剑静帧/双剑死锁", "破第四面墙视线陷阱", "伪精确宏规则污染"):
        if want not in t8:
            print("验错自检失败，E012新动作Bug检查没查到：", want)
            return False
    e9, n9 = check("```\n10秒，16:9。\n分镜一（0-5秒）｜他唤出雷电光刃阵，石柱倒塌砸向积水，他跃上断石柱奔跑；双刃死死咬合，双兵全力对冲，硬架后再硬碰再全速对撞。\n分镜二（5-10秒）｜天空骤然被红云染成暗红，最后1秒镜头减速停在双人对峙。\n不要字幕，不要背景音乐。\n```")
    te9, tn9 = "\n".join(e9), "\n".join(n9)
    for want in ("长时双人武器咬合/对称对冲硬阻断", "跳过「甩镜至人物建立威胁关系」", "反复出现", "结尾减速停在对峙硬阻断"):
        if want not in te9:
            print("验错自检失败，E016硬阻断检查没查到：", want)
            return False
    for want in ("能量剑变闪电图标提醒", "无因果天空骤然变色提醒"):
        if want not in tn9:
            print("验错自检失败，E016提醒检查没查到：", want)
            return False
    # 裸时间戳行（0-2秒：）＋ 散文一镜到底裸稿防放水回归校验（v4.4）
    e10, n10 = check("10秒，16:9。\n0-2秒：重甲战士与5.5 米魔兽相距十米。\n2-7秒：双刃死死咬合僵持不动。\n7-10秒：镜头减速停在对峙。\n不要字幕，不要背景音乐。")
    te10, tn10 = "\n".join(e10), "\n".join(n10)
    for want in ("长时双人武器咬合/对称对冲硬阻断", "结尾减速停在对峙硬阻断"):
        if want not in te10:
            print("验错自检失败，裸时间戳稿硬阻断放水：", want)
            return False
    if "抽象米数距离" not in tn10 or "5.5 米" not in tn10:
        print("验错自检失败，带小数/空格的抽象米数（5.5 米）没查到")
        return False
    e11, _ = check("15秒，16:9。黑甲战士扑向巨兽，双刃死死咬合僵持不动，最后镜头缓拉停在双人对峙。不要字幕，不要背景音乐。")
    if len(e11) < 2:
        print("验错自检失败，无时间戳散文裸稿硬阻断放水：", e11)
        return False
    # 防过度约束（错65）：前戏铺垫＋三色冲击帧＋0.8s慢镜收刀定格应零报错通过
    e12, _ = check("```\n8秒，16:9。\n0-2秒：暴雨夜，林川缓步踏入废弃船厂，手按刀柄，低沉起势。\n2-5秒：贴地低机位甩跟，他单手拔刀错身劈斩，刀锋破甲瞬闪三色冲击帧。\n5-8秒：敌刃断飞砸墙，0.8秒慢镜收刀入鞘，刀柄落定，雨水沿刃尖滴落。\n不要字幕，不要背景音乐。\n```")
    if e12:
        print("验错自检失败，合规高燃稿（前戏+三色冲击帧+慢镜收刀）被过度误报：", e12)
        return False
    # v4.8 反污染与多镜头保护项自相矛盾回归校验
    e13, _ = check("```\n6秒，9:16。\n镜头1（0-3秒）｜客厅中景，主色 #A0B0C0，palette=cold。\n镜头2（3-6秒）｜她转身离去。\n【保护项】不要字幕，不要背景音乐，不要多镜头剪辑。\n```")
    te13 = "\n".join(e13)
    for want in ("#A0B0C0", "palette=", "自相矛盾"):
        if want not in te13:
            print("验错自检失败，v4.8 反污染/多镜头自相矛盾没查到：", want)
            return False
    # 错66 空间距离与双人同框变身软提醒回归校验（仅提醒，不误杀报错）
    e14, n14 = check("```\n6秒，16:9。\n镜头1（0-3秒）｜两人相隔两步对立在石柱旁。\n镜头2（3-6秒）｜双人同时变身爆出气浪。\n不要字幕，不要背景音乐。\n```")
    tn14 = "\n".join(n14)
    if e14 or "双人同框同步变身" not in tn14 or "开场近距横版对峙" not in tn14:
        print("验错自检失败，错66 软提醒校验异常：", e14, n14)
        return False
    # 错67 视频槽挂载身高对比图硬阻断 ＋ 双人全身同屏软提醒回归校验
    e15, n15 = check("```\n6秒，16:9。\n【人物与场景锁定】人物身高对比图参考 @图片6。\n镜头1（0-3秒）｜双人全身站立在露台。\n镜头2（3-6秒）｜两人继续挥砍。\n不要字幕，不要背景音乐。\n```")
    if not any("错67" in e and "身高对比图" in e for e in e15) or not any("错67" in n for n in n15):
        print("验错自检失败，错67 硬阻断/提醒校验异常：", e15, n15)
        return False
    return True


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        ok = selftest()
        print("验错自检通过" if ok else "")
        sys.exit(0 if ok else 1)
    want_review = "--review" in args
    if want_review:
        args.remove("--review")
    script = None
    if "--script" in args:
        i = args.index("--script")
        script = open(args[i + 1], encoding="utf-8").read()
        del args[i:i + 2]
    if not args:
        print(__doc__)
        sys.exit(2)
    draft = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8").read()
    errors, notes = check(draft, script)
    for e in errors:
        print("错误 ", e)
    for n in notes:
        print("提醒 ", n)
    if script is None:
        print("（没给 --script，台词完整性没查）")
    if want_review:
        print(review(draft))
    print(MANUAL)
    print("通过" if not errors else f"未通过：{len(errors)} 个错误")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
