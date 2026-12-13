#!/usr/bin/env python3
"""
Open-Previs Local Director Workbench Server (http://127.0.0.1:8787)
Zero external dependencies (pure Python 3 stdlib).
Bridges:
  1. Blender 5.2 (.blend GUI launch + 1080p 24fps Playblast MP4 player + keyframe check gallery)
  2. short-drama-kb QA Gates (check_errors.py + check_copy.py + check_director_grade.py)
  3. Updream CLI (live auth/credits, projects, real video & image model schemas, asset upload,
     and explicit user-confirmed video/image generation with live progress polling)
"""

from __future__ import annotations

import json
import mimetypes
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import uuid
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8787

WORKBENCH_DIR = Path(__file__).resolve().parent
MEDIA_ROOT = Path(r"C:\Users\Administrator\Videos\OpenPrevis")
KB_ROOT = Path(r"g:\个人知识库\gemini\short-drama-kb")
UPDREAM_EXE = Path(r"C:\Users\Administrator\bin\updream.exe")
BLENDER_EXE = Path(r"F:\blender.exe")

# In-memory job tracker for background tasks (Playblast / Updream generation)
JOBS: dict[str, dict] = {}
JOBS_LOCK = threading.Lock()


def find_updream() -> str:
    if UPDREAM_EXE.exists():
        return str(UPDREAM_EXE)
    return shutil.which("updream") or "updream"


def run_updream_json(args: list[str], timeout: int = 25) -> dict:
    cmd = [find_updream(), *args]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=timeout,
        )
        raw = (proc.stdout or "").strip()
        if raw:
            try:
                return json.loads(raw)
            except Exception:
                pass
        return {"ok": False, "error": {"message": (proc.stderr or raw or f"rc={proc.returncode}")[:400]}}
    except Exception as exc:
        return {"ok": False, "error": {"message": str(exc)}}


def check_blender_mcp() -> bool:
    s = socket.socket()
    s.settimeout(0.35)
    try:
        s.connect(("127.0.0.1", 9876))
        return True
    except Exception:
        return False
    finally:
        s.close()


def detect_gpu() -> str:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            timeout=3,
        ).strip()
        return out or "Unknown GPU"
    except Exception:
        return "Local GPU"


def load_preset_bundle() -> dict:
    wuxia_dir = MEDIA_ROOT / "wuxia_30s"
    prompt_v2 = wuxia_dir / "wuxia_30s_master_prompt_v2.txt"
    prompt_path = prompt_v2 if prompt_v2.exists() else (wuxia_dir / "wuxia_30s_master_prompt.txt")
    assets_path = wuxia_dir / "wuxia_30s_asset_prompts.json"
    mp4_path = wuxia_dir / "wuxia_corridor_30s_1080p_24fps.mp4"
    blend_path = wuxia_dir / "wuxia_corridor_30s_onetake.blend"

    checks = []
    if wuxia_dir.exists():
        for f in sorted(wuxia_dir.glob("check_*.png")):
            checks.append({"name": f.name, "url": f"/media/wuxia_30s/{f.name}"})

    asset_prompts = {}
    if assets_path.exists():
        try:
            asset_prompts = json.loads(assets_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    local_videos = []
    local_images = []
    if MEDIA_ROOT.exists():
        for f in sorted(MEDIA_ROOT.rglob("*.mp4")):
            rel = f.relative_to(MEDIA_ROOT).as_posix()
            local_videos.append({"name": f.name, "rel": rel, "path": str(f), "url": f"/media/{rel}", "size_kb": f.stat().st_size // 1024})
        for ext in ("*.png", "*.jpg", "*.jpeg"):
            for f in sorted(MEDIA_ROOT.rglob(ext)):
                if f.name.startswith("check_"):
                    continue
                rel = f.relative_to(MEDIA_ROOT).as_posix()
                local_images.append({"name": f.name, "rel": rel, "path": str(f), "url": f"/media/{rel}"})

    return {
        "title": "中国雨夜朱红长廊 · 玄衣剑客 1v6 港片武侠一镜到底（30s）",
        "prompt": prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else "",
        "prompt_source": prompt_path.name,
        "playblast_exists": mp4_path.exists(),
        "playblast_path": str(mp4_path),
        "playblast_url": "/media/wuxia_30s/wuxia_corridor_30s_1080p_24fps.mp4",
        "playblast_size_kb": (mp4_path.stat().st_size // 1024) if mp4_path.exists() else 0,
        "blend_path": str(blend_path),
        "check_frames": checks,
        "asset_prompts": asset_prompts,
        "local_videos": local_videos,
        "local_images": local_images,
    }


NEGATIVE_REPLACEMENTS = [
    (r"(?:严禁|禁止|不要|别|切忌|绝不)\s*高踢", "所有腿法严格控制在腰带以下低线发力"),
    (r"(?:严禁|禁止|不要|别|切忌)\s*(?:蓄力|后拉蓄力|大幅蓄力)", "出招零后拉，肢体首个可见动作即沿护架原地直线直击目标"),
    (r"(?:严禁|禁止|不要|别|切忌)\s*(?:看镜头|直视镜头|瞥镜头)", "双眸与躯干正面死锁对手方位"),
    (r"(?:严禁|禁止|不要|别|切忌)\s*(?:后退|碎步后退|退缩)", "重心前压贴步紧跟，始终占据进攻主轴"),
    (r"(?:严禁|禁止|不要|别|切忌)\s*站桩", "未交手时保持重心微沉、呼吸起伏与步距微调的临战活态"),
    (r"\bno high kicks\b", "every kick stays below belt height"),
    (r"\bzero windup\b", "the first visible motion of a limb IS the strike itself, launched from where the hands rest at guard"),
    (r"\bno windup\b", "the first visible motion of a limb IS the strike itself"),
    (r"\bno blocking\b", "intercepts directly into the incoming strike line"),
    (r"\bwithout retreating\b", "stays glued forward"),
]

JARGON_TERMS = [
    ("bai-jong", "窄侧身强侧在前、后脚跟微抬悬空的轻弹性站姿"),
    ("pak sao", "后手掌心顺势拍按压住对方前臂护手的同时前拳穿击"),
    ("lop sao", "顺势扣腕向己方腰侧猛拉令其重心前倾撞上迎面击打"),
    ("jeet tek", "对方刚抬步刹那低线脚外刃直截迎击其前膝"),
    ("biu jee", "贴身短距指尖并拢沿中线直线贯刺咽喉/眼眶"),
    ("白桩", "窄侧身强侧在前、双膝微屈、后脚跟微抬的轻弹性起手几何"),
    ("拍手", "后掌轻拍按压对方护手腕侧同时前手沿中线直穿"),
    ("拉手", "顺势扣腕向己方腰侧猛拉破坏其平衡"),
]

UNCONVENTIONAL_MOVES = [
    ("反手拳", "网球反手抽球 / 反手耳光类比 + 指节背面先触目标 + 头部向侧方猛甩"),
    ("反手鞭拳", "网球反手抽球类比 + 指节背面戴表侧先砸太阳穴 + 头向侧方猛甩"),
    ("backfist", "tennis backhand / backhand slap analogy + back of knuckles striking first + head snaps SIDEWAYS"),
    ("后蹬", "骡子后蹬类比 + 脚跟平面正中撞击腹部 + 对手向后折腰飞出"),
    ("侧踹", "一脚踹关沉重铁门类比 + 脚外刃/脚跟先行顶中膝/胸 + 沿直线倒滑"),
]


def sanitize_prompt_v14(prompt_text: str, style_track: str = "hk_wuxia") -> dict:
    cleaned = prompt_text
    neg_hits = []
    for pat, repl in NEGATIVE_REPLACEMENTS:
        matches = list(re.finditer(pat, cleaned, flags=re.IGNORECASE))
        if matches:
            for m in matches:
                neg_hits.append({"found": m.group(0), "replacement": repl})
            cleaned = re.sub(pat, repl, cleaned, flags=re.IGNORECASE)

    jargon_hits = []
    low = prompt_text.lower()
    for term, advice in JARGON_TERMS:
        if term.lower() in low:
            jargon_hits.append({"term": term, "advice": advice})

    unconv_hits = []
    for mv, anchor in UNCONVENTIONAL_MOVES:
        if mv.lower() in low:
            unconv_hits.append({"move": mv, "anchor": anchor})

    bloat_warn = None
    if style_track in ("jkd", "wingchun") and len(prompt_text) > 2600:
        bloat_warn = f"写实近身格斗（{style_track.upper()}）当前 {len(prompt_text)} 字偏重：按 v2.0 实测回滚教训，写实肉搏 10-15s 建议精炼至 1200-2400 字（每拍 1-2s，避免冗长拆解导致模型丢核心事实）。"

    return {
        "ok": True,
        "data": {
            "style_track": style_track,
            "original_len": len(prompt_text),
            "cleaned_len": len(cleaned),
            "negative_hits": neg_hits,
            "jargon_hits": jargon_hits,
            "unconventional_hits": unconv_hits,
            "bloat_warning": bloat_warn,
            "cleaned_prompt": cleaned,
        },
    }


KB_LIVE_CARDS = {
    "melee_jkd_wc": {
        "title": "写实近战截拳道与咏春独立插件卡（56份武术库）",
        "track": "jkd / wingchun",
        "rel_path": ".claude/skills/fight-combat/references/写实近战截拳道与咏春独立插件卡.md",
    },
    "v2v_recov_p03": {
        "title": "V2V 二次多机位覆盖与 2D 平面站位工程（P0-1 + P0-3）",
        "track": "recov / 2d",
        "rel_path": ".claude/skills/exec-seedance25/references/V2V二次多机位覆盖与平面站位工程.md",
    },
    "art_engine6": {
        "title": "质感前置与场景美学自动润色引擎（含《丑狐》双态反差 + C1-C4色板）",
        "track": "image",
        "rel_path": ".claude/skills/art-image/references/质感前置与场景美学自动润色引擎.md",
    },
    "fight_v16": {
        "title": "史诗打斗 v16 全量核心引擎（3A / 港片武侠 / 仙侠）",
        "track": "hk_wuxia / v16_epic",
        "rel_path": ".claude/skills/fight-combat/references/史诗打斗v16全量核心引擎.md",
    },
    "clay_previs": {
        "title": "Blender 3D 与白模预演调用体系（Adila 8法 + 六阶段闭环）",
        "track": "3d / clay",
        "rel_path": ".claude/skills/exec-seedance25/references/Blender3D与白模预演调用体系.md",
    },
    "tigran_acting": {
        "title": "克制表演与 Tigran 五阶活眼调度",
        "track": "emotion / drama",
        "rel_path": ".claude/skills/perf-restrained/SKILL.md",
    },
}


def list_kb_live_cards() -> list[dict]:
    items = []
    for cid, meta in KB_LIVE_CARDS.items():
        fp = KB_ROOT / meta["rel_path"]
        exists = fp.exists()
        chars = len(fp.read_text(encoding="utf-8", errors="ignore")) if exists else 0
        mtime = time.strftime("%m-%d %H:%M", time.localtime(fp.stat().st_mtime)) if exists else ""
        items.append({
            "id": cid,
            "title": meta["title"],
            "track": meta["track"],
            "rel_path": meta["rel_path"],
            "exists": exists,
            "chars": chars,
            "mtime": mtime,
        })
    return items


def read_kb_live_card(cid: str) -> dict:
    meta = KB_LIVE_CARDS.get(cid)
    if not meta:
        return {"ok": False, "error": f"未知知识卡 ID: {cid}"}
    fp = KB_ROOT / meta["rel_path"]
    if not fp.exists():
        return {"ok": False, "error": f"主库文件不存在: {meta['rel_path']}"}
    text = fp.read_text(encoding="utf-8", errors="ignore")
    return {
        "ok": True,
        "data": {
            "id": cid,
            "title": meta["title"],
            "rel_path": meta["rel_path"],
            "chars": len(text),
            "content": text[:16000],
            "truncated": len(text) > 16000,
        },
    }


def run_kb_live_search(preset: str, query: str) -> dict:
    script = KB_ROOT / "tools" / "search_kb.py"
    if not script.exists():
        return {"ok": False, "error": f"未找到检索脚本: {script}"}
    cmd = ["python", str(script)]
    if preset and preset != "all":
        cmd.extend(["--preset", preset])
    q_parts = [w for w in re.split(r"\s+", (query or "").strip()) if w]
    cmd.extend(q_parts)
    t0 = time.time()
    try:
        p = subprocess.run(
            cmd,
            cwd=str(KB_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=15,
        )
        ms = int((time.time() - t0) * 1000)
        return {
            "ok": p.returncode == 0,
            "elapsed_ms": ms,
            "cmd": " ".join(["python tools/search_kb.py", *(cmd[2:])]),
            "output": (p.stdout or p.stderr or "").strip()[:12000],
        }
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def run_qa_gates(prompt_text: str, track: str = "clay") -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        tf.write(prompt_text)
        tmp_path = tf.name
    try:
        res = {"char_count": len(prompt_text), "track": track, "kb_provenance": []}
        for key, script, extra in [
            ("check_errors", KB_ROOT / "tools" / "check_errors.py", []),
            ("check_copy", KB_ROOT / "tools" / "check_copy.py", []),
        ]:
            p = subprocess.run(
                ["python", str(script), tmp_path, *extra],
                cwd=str(KB_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=15,
            )
            res[key] = {"pass": p.returncode == 0, "rc": p.returncode, "output": (p.stdout + "\n" + p.stderr).strip()[:1600]}
            res["kb_provenance"].append(f"tools/{script.name}")

        # Live-linked to short-drama-kb v5.4 check_director_grade.py native modes (full / melee / recov)
        mode_map = {
            "hk_wuxia": ("fight", "full", "fight_v16"),
            "v16_epic": ("fight", "full", "fight_v16"),
            "fight": ("fight", "full", "fight_v16"),
            "jkd": ("fight", "melee", "melee_jkd_wc"),
            "wingchun": ("fight", "melee", "melee_jkd_wc"),
            "melee": ("fight", "melee", "melee_jkd_wc"),
            "recov": ("fight", "recov", "v2v_recov_p03"),
            "drama": ("drama", "full", "tigran_acting"),
            "emotion": ("emotion", "full", "tigran_acting"),
        }
        if track in mode_map:
            g_track, g_mode, card_id = mode_map[track]
            p3 = subprocess.run(
                [
                    "python",
                    str(KB_ROOT / "tools" / "check_director_grade.py"),
                    tmp_path,
                    "--track",
                    g_track,
                    "--mode",
                    g_mode,
                    "--min-score",
                    "90",
                ],
                cwd=str(KB_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=15,
            )
            res["check_director_grade"] = {
                "pass": p3.returncode == 0,
                "rc": p3.returncode,
                "mode": g_mode,
                "output": (p3.stdout + "\n" + p3.stderr).strip()[:1800],
            }
            res["kb_provenance"].append(f"tools/check_director_grade.py --track {g_track} --mode {g_mode} --min-score 90")
            if card_id in KB_LIVE_CARDS:
                res["kb_provenance"].append(KB_LIVE_CARDS[card_id]["rel_path"])
        else:
            res["check_director_grade"] = {
                "pass": True,
                "rc": 0,
                "mode": "clay",
                "output": "白模/2D站位图预演通道（档 C / C+ 脱壳合同）：免强跑纯文生字数门禁，已按 0 错 / 0 抄双门禁核验。",
            }
            res["kb_provenance"].append(KB_LIVE_CARDS["clay_previs"]["rel_path"])
        return {"ok": True, "data": res}
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


def start_updream_job(payload: dict) -> dict:
    """
    HARD SAFETY LOCK: Refuses execution unless confirmed_by_user == True!
    Spawns background worker thread to run updream generate image|video, poll progress,
    and download result locally for instant playback.
    """
    if payload.get("confirmed_by_user") is not True:
        return {"ok": False, "error": "安全拦截：必须由用户在确认弹窗点击「确认扣费并生成」后才会调用 Updream CLI！"}

    kind = payload.get("kind", "video")  # "video" or "image"
    project_id = str(payload.get("project_id", "")).strip()
    model = str(payload.get("model", "")).strip()
    prompt = str(payload.get("prompt", "")).strip()
    title = str(payload.get("title", f"Workbench_{kind}")).strip()
    params = payload.get("params") or {}

    if not project_id or not model or not prompt:
        return {"ok": False, "error": "缺少必填字段：project_id / model / prompt"}

    job_id = str(uuid.uuid4())[:8]
    job = {
        "job_id": job_id,
        "kind": kind,
        "model": model,
        "project_id": project_id,
        "status": "starting",
        "progress": 5,
        "logs": [f"[{time.strftime('%H:%M:%S')}] 已收到用户明确确认，提交 Updream {kind} 任务 (model={model}, params={json.dumps(params, ensure_ascii=False)})"],
        "result_urls": [],
        "local_files": [],
        "node_id": None,
        "task_id": None,
        "canvas_url": f"https://www.updream.cn/canvas?project={project_id}",
        "error": None,
    }
    with JOBS_LOCK:
        JOBS[job_id] = job

    def worker():
        def log(msg: str):
            with JOBS_LOCK:
                job["logs"].append(f"[{time.strftime('%H:%M:%S')}] {msg}")

        try:
            pfile = WORKBENCH_DIR / f"_job_{job_id}_params.json"
            pfile.write_text(json.dumps(params, ensure_ascii=False, indent=2), encoding="utf-8")

            cmd = [
                find_updream(),
                "generate",
                kind,
                "--project",
                project_id,
                "--new-node",
                "--title",
                title,
                "--model",
                model,
                "--prompt",
                prompt,
                "--params-json",
                str(pfile),
                "--wait",
                "--wait-timeout",
                "12m",
                "--interval",
                "4s",
            ]
            log("执行命令: updream generate " + kind + f" --model {model} --new-node --wait")
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="ignore",
            )

            # Read stderr in a separate thread for live progress updates
            def read_stderr():
                assert proc.stderr is not None
                for line in proc.stderr:
                    line = line.strip()
                    if not line:
                        continue
                    log(line)
                    m = re.search(r"progress=(\d+)", line)
                    if m:
                        with JOBS_LOCK:
                            job["progress"] = int(m.group(1))
                            job["status"] = "processing"

            t_err = threading.Thread(target=read_stderr, daemon=True)
            t_err.start()
            stdout_data = proc.stdout.read() if proc.stdout else ""
            proc.wait()
            t_err.join(timeout=2)

            try:
                resp = json.loads(stdout_data)
            except Exception:
                resp = {"ok": False, "error": {"message": stdout_data[:500] or f"exit={proc.returncode}"}}

            if resp.get("ok"):
                data = resp.get("data", {})
                task = data.get("task", {})
                urls = task.get("result_urls") or []
                out_dir = MEDIA_ROOT / "workbench_outputs"
                out_dir.mkdir(parents=True, exist_ok=True)
                local_urls = []
                for idx, u in enumerate(urls):
                    ext = ".mp4" if kind == "video" else ".png"
                    if ".jpg" in u.lower():
                        ext = ".jpg"
                    elif ".webp" in u.lower():
                        ext = ".webp"
                    dst = out_dir / f"{kind}_{job_id}_{idx}{ext}"
                    try:
                        urllib.request.urlretrieve(u, dst)
                        rel = dst.relative_to(MEDIA_ROOT).as_posix()
                        local_urls.append({"name": dst.name, "path": str(dst), "url": f"/media/{rel}", "remote_url": u})
                        log(f"成片已下载到本地: {dst}")
                    except Exception as de:
                        log(f"下载失败（可点画布链接查看）: {de}")

                with JOBS_LOCK:
                    job["status"] = "completed"
                    job["progress"] = 100
                    job["node_id"] = data.get("node_id")
                    job["task_id"] = data.get("task_id")
                    job["result_urls"] = urls
                    job["local_files"] = local_urls
                log("任务完成！进度 100%")
            else:
                err_msg = resp.get("error", {}).get("message") or str(resp)
                with JOBS_LOCK:
                    job["status"] = "failed"
                    job["error"] = err_msg
                log(f"任务失败: {err_msg}")
        except Exception as exc:
            with JOBS_LOCK:
                job["status"] = "failed"
                job["error"] = str(exc)
            log(f"运行异常: {exc}")

    threading.Thread(target=worker, daemon=True).start()
    return {"ok": True, "job_id": job_id}


class WorkbenchHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return  # quiet console

    def _send_json(self, obj: dict, code: int = 200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def _serve_file_with_range(self, file_path: Path):
        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        file_size = file_path.stat().st_size
        ctype, _ = mimetypes.guess_type(str(file_path))
        ctype = ctype or "application/octet-stream"
        range_header = self.headers.get("Range")
        if range_header and range_header.startswith("bytes="):
            m = re.match(r"bytes=(\d*)-(\d*)", range_header)
            start = int(m.group(1)) if m and m.group(1) else 0
            end = int(m.group(2)) if m and m.group(2) else file_size - 1
            end = min(end, file_size - 1)
            length = max(0, end - start + 1)
            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
            self.send_header("Content-Length", str(length))
            self.end_headers()
            with open(file_path, "rb") as f:
                f.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = f.read(min(65536, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        else:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(file_size))
            self.end_headers()
            with open(file_path, "rb") as f:
                shutil.copyfileobj(f, self.wfile)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            idx = WORKBENCH_DIR / "index.html"
            self._serve_file_with_range(idx)
            return

        if path.startswith("/media/"):
            rel = urllib.parse.unquote(path[len("/media/"):])
            target = (MEDIA_ROOT / rel).resolve()
            if not str(target).startswith(str(MEDIA_ROOT.resolve())):
                self.send_error(HTTPStatus.FORBIDDEN)
                return
            self._serve_file_with_range(target)
            return

        if path == "/api/bootstrap":
            auth = run_updream_json(["auth", "status"])
            projs = run_updream_json(["project", "list", "--size", "20"])
            vmodels = run_updream_json(["model", "list", "--type", "video"])
            imodels = run_updream_json(["model", "list", "--type", "image"])
            self._send_json({
                "ok": True,
                "gpu": detect_gpu(),
                "blender_mcp_online": check_blender_mcp(),
                "blender_exe_exists": BLENDER_EXE.exists(),
                "auth": auth.get("data", {}) if auth.get("ok") else {"error": auth.get("error")},
                "projects": projs.get("data", {}).get("projects", []) if projs.get("ok") else [],
                "video_models": vmodels.get("data", {}).get("models", []) if vmodels.get("ok") else [],
                "image_models": imodels.get("data", {}).get("models", []) if imodels.get("ok") else [],
                "preset": load_preset_bundle(),
                "kb_cards": list_kb_live_cards(),
            })
            return

        if path == "/api/kb/cards":
            self._send_json({"ok": True, "cards": list_kb_live_cards()})
            return

        if path == "/api/kb/card":
            qs = urllib.parse.parse_qs(parsed.query)
            cid = (qs.get("id") or [""])[0].strip()
            resp = read_kb_live_card(cid)
            self._send_json(resp, 200 if resp.get("ok") else 404)
            return

        if path == "/api/status":
            auth = run_updream_json(["auth", "status"])
            self._send_json({
                "ok": True,
                "gpu": detect_gpu(),
                "blender_mcp_online": check_blender_mcp(),
                "auth": auth.get("data", {}) if auth.get("ok") else {"error": auth.get("error")},
            })
            return

        if path == "/api/img_proxy":
            qs = urllib.parse.parse_qs(parsed.query)
            target_url = (qs.get("url") or [""])[0].strip()
            parsed_u = urllib.parse.urlparse(target_url)
            host = (parsed_u.hostname or "").lower()
            allowed = host.endswith("hdslb.com") or host.endswith("biliapi.net") or host.endswith("updream.cn")
            if parsed_u.scheme not in ("http", "https") or not allowed:
                self.send_error(HTTPStatus.FORBIDDEN)
                return
            try:
                req = urllib.request.Request(
                    target_url,
                    headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.updream.cn/"},
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = resp.read()
                    ctype = resp.headers.get("Content-Type") or "image/png"
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "public, max-age=3600")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except Exception as exc:
                self.send_error(HTTPStatus.BAD_GATEWAY, str(exc))
            return

        if path == "/api/updream/assets":
            qs = urllib.parse.parse_qs(parsed.query)
            pid = (qs.get("project_id") or [""])[0].strip()
            if not pid:
                self._send_json({"ok": False, "error": "缺少 project_id"}, 400)
                return
            imgs = run_updream_json(["asset", "list", "--project", pid, "--type", "image"])
            vids = run_updream_json(["asset", "list", "--project", pid, "--type", "video"])
            self._send_json({
                "ok": True,
                "project_id": pid,
                "images": imgs.get("data", {}).get("assets", []) if imgs.get("ok") else [],
                "videos": vids.get("data", {}).get("assets", []) if vids.get("ok") else [],
            })
            return

        if path.startswith("/api/jobs/"):
            jid = path.split("/")[-1]
            with JOBS_LOCK:
                job = JOBS.get(jid)
            if not job:
                self._send_json({"ok": False, "error": "Job not found"}, 404)
                return
            self._send_json({"ok": True, "job": job})
            return

        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        body = self._read_json_body()

        if path == "/api/qa/run":
            self._send_json(run_qa_gates(body.get("prompt", ""), body.get("track", "clay")))
            return

        if path == "/api/kb/search":
            self._send_json(run_kb_live_search(body.get("preset", "fight"), body.get("query", "")))
            return

        if path == "/api/prompt/sanitize":
            self._send_json(sanitize_prompt_v14(body.get("prompt", ""), body.get("style_track", "hk_wuxia")))
            return

        if path == "/api/blocking/save":
            import base64
            b64_data = str(body.get("data_base64", ""))
            filename = re.sub(r"[^a-zA-Z0-9._\-\u4e00-\u9fa5]", "_", str(body.get("filename", "blocking_diagram.png")))
            upload_cloud = bool(body.get("upload_to_updream", False))
            project_id = str(body.get("project_id", "")).strip()
            if not b64_data:
                self._send_json({"ok": False, "error": "缺少 2D 站位图图像数据"}, 400)
                return
            if "," in b64_data:
                b64_data = b64_data.split(",", 1)[1]
            out_dir = MEDIA_ROOT / "blocking_diagrams"
            out_dir.mkdir(parents=True, exist_ok=True)
            dst = out_dir / f"{int(time.time())}_{filename}"
            dst.write_bytes(base64.b64decode(b64_data))
            rel = dst.relative_to(MEDIA_ROOT).as_posix()
            result = {"ok": True, "local_path": str(dst), "local_url": f"/media/{rel}", "remote_url": None}
            if upload_cloud and project_id:
                up = run_updream_json(["asset", "upload", str(dst), "--project", project_id, "--name", dst.name], timeout=120)
                if up.get("ok") and up.get("data", {}).get("asset", {}).get("url"):
                    result["remote_url"] = up["data"]["asset"]["url"]
                else:
                    result["upload_warning"] = up.get("error", {}).get("message") or str(up)
            self._send_json(result)
            return

        if path == "/api/blender/open":
            blend_path = Path(body.get("blend_path") or (MEDIA_ROOT / "wuxia_30s" / "wuxia_corridor_30s_onetake.blend"))
            if not BLENDER_EXE.exists():
                self._send_json({"ok": False, "error": f"未找到 Blender: {BLENDER_EXE}"}, 400)
                return
            cmd = [str(BLENDER_EXE)]
            if blend_path.exists():
                cmd.append(str(blend_path))
            subprocess.Popen(cmd)
            self._send_json({"ok": True, "message": f"已启动 Blender 桌面窗口: {blend_path.name}"})
            return

        if path == "/api/updream/project/create":
            name = (body.get("name") or "").strip()
            if not name:
                self._send_json({"ok": False, "error": "项目名称不能为空"}, 400)
                return
            resp = run_updream_json(["project", "create", "--name", name, "--use"])
            self._send_json(resp)
            return

        if path == "/api/updream/upload":
            local_path = Path(body.get("local_path", ""))
            project_id = str(body.get("project_id", "")).strip()
            if not local_path.exists() or not project_id:
                self._send_json({"ok": False, "error": "本地文件不存在或未选项目"}, 400)
                return
            remote_name = f"{local_path.stem}_{int(time.time()) % 10000}{local_path.suffix}"
            resp = run_updream_json(["asset", "upload", str(local_path), "--project", project_id, "--name", remote_name], timeout=120)
            self._send_json(resp)
            return

        if path == "/api/updream/upload_b64":
            import base64
            project_id = str(body.get("project_id", "")).strip()
            filename = re.sub(r"[^a-zA-Z0-9._\-\u4e00-\u9fa5]", "_", str(body.get("filename", "upload.png")))
            b64_data = str(body.get("data_base64", ""))
            if not project_id or not b64_data:
                self._send_json({"ok": False, "error": "缺少 project_id 或文件内容"}, 400)
                return
            if "," in b64_data:
                b64_data = b64_data.split(",", 1)[1]
            up_dir = MEDIA_ROOT / "workbench_uploads"
            up_dir.mkdir(parents=True, exist_ok=True)
            tmp_file = up_dir / f"{int(time.time())}_{filename}"
            tmp_file.write_bytes(base64.b64decode(b64_data))
            resp = run_updream_json(["asset", "upload", str(tmp_file), "--project", project_id, "--name", tmp_file.name], timeout=120)
            self._send_json(resp)
            return

        if path == "/api/updream/generate":
            resp = start_updream_job(body)
            self._send_json(resp, 200 if resp.get("ok") else 400)
            return

        self.send_error(HTTPStatus.NOT_FOUND)


def main():
    WORKBENCH_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((HOST, PORT), WorkbenchHandler)
    print(f"Open-Previs Local Director Workbench running at http://{HOST}:{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
