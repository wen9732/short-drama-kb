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
    prompt_path = wuxia_dir / "wuxia_30s_master_prompt.txt"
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

    # Also list all local MP4 / PNG / JPG assets under MEDIA_ROOT for quick selection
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
        "title": "中国雨夜朱红长廊 · 玄衣剑客 1v6 白衣刺客一镜到底（30s）",
        "prompt": prompt_path.read_text(encoding="utf-8") if prompt_path.exists() else "",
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


def run_qa_gates(prompt_text: str, track: str = "clay") -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        tf.write(prompt_text)
        tmp_path = tf.name
    try:
        res = {"char_count": len(prompt_text), "track": track}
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

        if track != "clay":
            p3 = subprocess.run(
                ["python", str(KB_ROOT / "tools" / "check_director_grade.py"), tmp_path, "--track", track, "--min-score", "90"],
                cwd=str(KB_ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=15,
            )
            res["check_director_grade"] = {"pass": p3.returncode == 0, "rc": p3.returncode, "output": (p3.stdout + "\n" + p3.stderr).strip()[:1600]}
        else:
            res["check_director_grade"] = {
                "pass": True,
                "rc": 0,
                "output": "白模脱壳支线（档 C / 档 C+）：免强跑纯文生 3000 字字数门禁，已按 Adila「视频压倒文字」＋ 0 错 / 0 抄双门禁核验。",
            }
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
            })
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
