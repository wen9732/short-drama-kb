#!/usr/bin/env python3
"""
Doubao-Seed-Audio 1.5 专属提示词质检器（tools/check_audio15.py）

零第三方依赖，专为 Seed-Audio 1.5（T2A / TA2A / TV2A / TAV2A / 音频分轨）设计，
与视频验错脚本 tools/check_errors.py 彻底物理隔离。

检查项：
1. 10,000 字符上限 & 360 秒（6 分钟）单次时长上限
2. >30 秒防截断检查（强制时间轴 + 建议全局段 [0.0s:总时长]）
3. 时间轴连续性/倒序/断档检查（自动放行合法嵌套微音效段）
4. 中英文语速密度校准（中文 >5.8 字/秒、英文 >4.2 词/秒告警防抢词）
5. 官方 1.5 硬红线：拦截 @视频 引用、拦截视频线语法污染（{} / @图N / 不要背景音乐）、提示无台词风险
6. 抽象词黑名单 & 漏写“只说引号内台词”提醒
7. 声音分离模式：拦截反向剔除表述（去掉/去除/不要XX声）、视觉外貌词与 >6 轨

用法：
  python tools/check_audio15.py prompt.txt
  python tools/check_audio15.py doc.md --all-blocks
  python tools/check_audio15.py sep.txt --mode separation
  python tools/check_audio15.py --selftest
"""

import argparse
import re
import sys
from pathlib import Path
from typing import List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MAX_CHARS = 10000
MAX_DURATION_S = 360.0

TIME_TAG_RE = re.compile(r"\[(\d+(?:\.\d+)?)s\s*:\s*(\d+(?:\.\d+)?)s\]")
QUOTE_RE = re.compile(r"[“\"「]([^”\"」]+)[”\"」]")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
LATIN_WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")

VAGUE_PHRASES = [
    "高级的音乐", "高级音乐", "史诗感配乐", "震撼音效",
    "很好听的", "动人的音乐", "专业配音",
    "cinematic music", "epic music", "nice voice", "good sound effect",
]

VIDEO_POLLUTION_PATTERNS = [
    (re.compile(r"@视频\d*"), "官方 1.5 明确不支持在提示词中写 @视频 / @视频1，模型会自动读取参考视频画面，请直接删除"),
    (re.compile(r"@图片?\d+"), "检测到视频/生图槽位语法 @图N/@图片N，音频线仅支持 @音频N"),
    (re.compile(r"\{[^}\n]{2,}\}"), "检测到视频线花括号台词语法 {...}，Seed-Audio 1.5 必须使用中文双引号 “...”"),
    (re.compile(r"不要背景音乐"), "检测到 Seedance 视频保护项「不要背景音乐」，1.5 音频线请改用「全程无背景音乐」"),
]

VISUAL_WORDS_SEPARATION = [
    "穿红衣服", "穿蓝衣服", "穿白衣服", "穿黑衣服", "穿蓝西装",
    "左边的人", "右边的人", "戴眼镜的", "画面里", "镜头里",
]

NEGATIVE_SEPARATION_PATTERNS = [
    re.compile(r"去掉[^，。\n]{1,12}声"),
    re.compile(r"去除[^，。\n]{1,12}声"),
    re.compile(r"删除[^，。\n]{1,12}声"),
    re.compile(r"给我去掉[^，。\n]{1,16}"),
]


def extract_code_blocks(text: str) -> List[str]:
    blocks = re.findall(r"```(?:text|txt|prompt)?\s*\n(.*?)```", text, flags=re.S)
    return [b.strip() for b in blocks if b.strip()]


def parse_segments(text: str) -> List[Tuple[float, float, str]]:
    matches = list(TIME_TAG_RE.finditer(text))
    segments = []
    for idx, m in enumerate(matches):
        start = float(m.group(1))
        end = float(m.group(2))
        body_start = m.end()
        body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        body = text[body_start:body_end].strip()
        segments.append((start, end, body))
    return segments


def analyze_dialogue_density(body: str, duration: float) -> Tuple[int, int, float, float]:
    quotes = QUOTE_RE.findall(body)
    joined = " ".join(quotes)
    cjk_count = len(CJK_RE.findall(joined))
    latin_words = len(LATIN_WORD_RE.findall(joined))
    cjk_rate = cjk_count / duration if duration > 0 else 0.0
    latin_rate = latin_words / duration if duration > 0 else 0.0
    return cjk_count, latin_words, cjk_rate, latin_rate


def lint_separation(text: str) -> Tuple[List[str], List[str], dict]:
    errors: List[str] = []
    warnings: List[str] = []
    char_count = len(text)
    if char_count > MAX_CHARS:
        errors.append(f"提示词长度 {char_count} 字符，超过上限 {MAX_CHARS}。")

    if "保留" not in text and "提取" not in text and "导出" not in text and "分成" not in text:
        warnings.append("声音分离建议显式正向写出每条音轨要保留/提取的声音。")

    for pat in NEGATIVE_SEPARATION_PATTERNS:
        m = pat.search(text)
        if m:
            errors.append(f"检测到反向剔除表述「{m.group(0)}」：音频分轨应正向描述每条音轨保留的声音。")

    for word in VISUAL_WORDS_SEPARATION:
        if word in text:
            errors.append(f"检测到视觉描述「{word}」：分轨只解析音频不看画面，请改用性别/音区/音色或原话台词。")

    track_hits = re.findall(r"(?:第\s*[一二三四五六1-6]\s*条音轨|[①②③④⑤⑥⑦⑧])", text)
    if len(track_hits) > 6:
        errors.append(f"检测到 {len(track_hits)} 条音轨描述，Seed-Audio 1.5 最多支持拆分 6 条音轨。")

    return errors, warnings, {"mode": "separation", "chars": char_count, "tracks_mentioned": len(track_hits)}


def lint_timeline_prompt(text: str) -> Tuple[List[str], List[str], dict]:
    errors: List[str] = []
    warnings: List[str] = []
    char_count = len(text)

    if char_count > MAX_CHARS:
        errors.append(f"提示词长度 {char_count} 字符，超过 Seed-Audio 1.5 上限 {MAX_CHARS}。")

    for pat, msg in VIDEO_POLLUTION_PATTERNS:
        m = pat.search(text)
        if m:
            errors.append(f"命中禁语「{m.group(0)}」：{msg}")

    if re.search(r"^\s*#{1,6}\s+", text, flags=re.M):
        warnings.append("提示词内含 Markdown 标题（# ...），粘贴前请清理为纯文本段落。")

    for phrase in VAGUE_PHRASES:
        if phrase.lower() in text.lower():
            warnings.append(f"检测到抽象形容词「{phrase}」：请替换为可听见的乐器、材质、动作与远近特征。")

    all_quotes = QUOTE_RE.findall(text)
    if not all_quotes:
        warnings.append("未检测到引号内的具体台词：官方 API 生成模式暂不支持纯音乐/无台词请求，否则可能直接报错。")

    segments = parse_segments(text)
    if not segments:
        dur_hint = re.search(r"(\d+)\s*秒", text)
        if dur_hint and int(dur_hint.group(1)) > 30:
            errors.append(f"提示词声称时长 {dur_hint.group(1)} 秒但未写 [起s:止s] 时间轴；超过 30 秒极易提前截断。")
        return errors, warnings, {"mode": "timeline", "chars": char_count, "segments": 0}

    max_end = max(end for _, end, _ in segments)
    if max_end > MAX_DURATION_S:
        errors.append(f"时间轴最大终点 {max_end:.1f}s，超过单次生成上限 {MAX_DURATION_S:.0f}s（6 分钟）。")

    global_seg = None
    body_segs = []
    for idx, seg in enumerate(segments):
        start, end, body = seg
        if end <= start:
            errors.append(f"时间段 [{start}s:{end}s] 终点不大于起点。")
            continue
        if idx == 0 and start == 0.0 and end >= max_end * 0.85 and len(segments) > 1:
            global_seg = seg
        else:
            body_segs.append(seg)

    if global_seg is None and max_end > 30:
        warnings.append("超过 30 秒但未检测到全局段 [0.0s:总时长]；建议补充全局段锁定底噪、空间感与配乐主次。")

    target_total = global_seg[1] if global_seg else max_end
    prev_end, prev_start = None, None
    total_cjk, total_latin = 0, 0

    for start, end, body in body_segs:
        dur = end - start
        cjk_n, latin_n, cjk_rate, latin_rate = analyze_dialogue_density(body, dur)
        total_cjk += cjk_n
        total_latin += latin_n

        is_nested = prev_start is not None and prev_end is not None and start >= prev_start and end <= prev_end
        if prev_end is not None and not is_nested:
            gap = start - prev_end
            if gap > 1.5:
                warnings.append(f"时间轴存在 {gap:.1f}s 空档 [{prev_end:.1f}s -> {start:.1f}s]，刻意留白建议连续写明静音底噪。")
            elif gap < -0.5 and start < prev_start:
                errors.append(f"时间段 [{start}s:{end}s] 出现倒序（早于上一段起点 {prev_start}s）。")

        if not is_nested:
            prev_start = start
            prev_end = max(prev_end or 0.0, end)

        if cjk_n > 0 and cjk_rate > 5.8:
            warnings.append(f"[{start:.1f}s:{end:.1f}s] 中文台词过密：{cjk_n} 字 / {dur:.1f}s（{cjk_rate:.1f} 字/秒，建议 ≤5.5）。")
        if latin_n > 0 and latin_rate > 4.2:
            warnings.append(f"[{start:.1f}s:{end:.1f}s] 英文台词过密：{latin_n} 词 / {dur:.1f}s（{latin_rate:.1f} 词/秒，建议 ≤4.0）。")

    if body_segs and global_seg and abs((prev_end or 0.0) - target_total) > 1.0:
        warnings.append(f"最后一段终点 {prev_end:.1f}s 与全局总时长 {target_total:.1f}s 不一致。")

    if "引号" not in text and "只朗读" not in text and all_quotes:
        warnings.append("有台词但未说明「人物只说引号内的台词」，建议在总述句补充以防误读说明文字。")

    return errors, warnings, {
        "mode": "timeline", "chars": char_count, "duration_s": target_total,
        "has_global_segment": global_seg is not None, "segments": len(body_segs),
        "dialogue_cjk_chars": total_cjk, "dialogue_latin_words": total_latin,
    }


def selftest() -> int:
    # 1. Valid 60s prompt should pass with 0 errors
    ok_prompt = (
        "生成一条60秒悬疑广播剧，人物只说引号内的台词。\n"
        "[0.0s:60.0s] 安静室内底噪，稀疏钢琴铺底低于人声。\n"
        "[0.0s:30.0s] 男子低声说道：“别动，听窗外。”\n"
        "[30.0s:60.0s] 女子轻声回道：“雨停了。”"
    )
    e1, _, _ = lint_timeline_prompt(ok_prompt)
    assert not e1, f"selftest valid prompt failed: {e1}"

    # 2. @视频 and video {} pollution must trigger errors
    bad_prompt = "按 @视频1 画面配音，男子说：{你好}，不要背景音乐。"
    e2, _, _ = lint_timeline_prompt(bad_prompt)
    assert len(e2) >= 3, f"selftest pollution failed: {e2}"

    # 3. Separation visual + negative wording must trigger errors
    bad_sep = "给我去掉背景音乐，把穿蓝西装的男人声音提取出来。"
    e3, _, _ = lint_separation(bad_sep)
    assert len(e3) >= 2, f"selftest separation failed: {e3}"

    print("check_audio15.py selftest OK")
    return 0


def print_report(label: str, errors: List[str], warnings: List[str], stats: dict) -> int:
    print(f"=== {label} ===")
    if stats["mode"] == "timeline":
        print(
            f"Chars: {stats['chars']}/{MAX_CHARS} | Duration: {stats.get('duration_s', 0):.1f}s | "
            f"Global: {'yes' if stats.get('has_global_segment') else 'no'} | "
            f"Segs: {stats.get('segments', 0)} | "
            f"Dialogue: {stats.get('dialogue_cjk_chars', 0)} CJK / {stats.get('dialogue_latin_words', 0)} EN"
        )
    else:
        print(f"Mode: separation | Chars: {stats['chars']}/{MAX_CHARS} | Tracks: {stats['tracks_mentioned']}")
    if not errors and not warnings:
        print("OK: No issues found.")
        return 0
    for err in errors:
        print(f"  [ERROR] {err}")
    for warn in warnings:
        print(f"  [WARN]  {warn}")
    return 1 if errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint Doubao-Seed-Audio 1.5 prompts.")
    parser.add_argument("file", nargs="?", help="Path to prompt file (.txt or .md)")
    parser.add_argument("--mode", choices=["auto", "timeline", "separation"], default="auto")
    parser.add_argument("--block", type=int, default=None)
    parser.add_argument("--all-blocks", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        return selftest()
    if not args.file:
        parser.print_help()
        return 2

    path = Path(args.file)
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 2

    raw = path.read_text(encoding="utf-8").strip()
    blocks = extract_code_blocks(raw) if path.suffix.lower() == ".md" else []
    if blocks:
        if args.all_blocks:
            targets = [(f"{path.name} [block {i}]", b) for i, b in enumerate(blocks, 1)]
        elif args.block is not None:
            targets = [(f"{path.name} [block {args.block}]", blocks[args.block - 1])]
        else:
            targets = [(f"{path.name} [block 1]", blocks[0])]
    else:
        targets = [(path.name, raw)]

    exit_code = 0
    for label, text in targets:
        mode = args.mode
        if mode == "auto":
            mode = "separation" if ("条音轨" in text or "分轨" in text or "提取「" in text) else "timeline"
        errors, warnings, stats = lint_separation(text) if mode == "separation" else lint_timeline_prompt(text)
        rc = print_report(label, errors, warnings, stats)
        if rc != 0:
            exit_code = rc
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
