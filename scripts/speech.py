"""The speech model that measures pronunciation: check, install, status, remove. Standard library only.

Everything is in <reports folder>/.speech and nowhere else: venv/ (Python with faster-whisper), models/<name>/,
cache/ (only while installing), install.json (progress) and install.log. The download runs in the background.
"""
import ctypes
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

import audio
from setup import HIDDEN, read_json, write

# name: (repository in huggingface.co, exact version, megabytes to download)
MODELS = {
    "large-v3": ("Systran/faster-whisper-large-v3", "edaa852ec7e145841d8ffdb056a99866b5f0a478", 3091),
    "distil-large-v3": ("Systran/faster-distil-whisper-large-v3", "c3058b475261292e64a0412df1d2681c06260fab", 1516),
    "medium.en": ("Systran/faster-whisper-medium.en", "a29b04bd15381511a9af671baec01072039215e3", 1530),
    "small.en": ("Systran/faster-whisper-small.en", "d1d751a5f8271d482d14ca55d9e2deeebbae577f", 486),
    "base.en": ("Systran/faster-whisper-base.en", "3d3d5dee26484f91867d81cb899cfcf72b96be6c", 148),
    "tiny.en": ("Systran/faster-whisper-tiny.en", "0d3d19a32d3338f10357c0889762bd8d64bbdeba", 78),
}
# megabytes: (download, on disk after installing)
LIBRARIES = (120, 400)
GPU_LIBRARIES = (1330, 2100)
DEAD = 45  # seconds without a sign of life from the installer
FILES = ["config.json", "preprocessor_config.json", "model.bin", "tokenizer.json", "vocabulary.*"]


def paths(base):
    base = Path(base) / ".speech"
    python = base / "venv" / ("Scripts/python.exe" if audio.WINDOWS else "bin/python")
    return {"base": base, "venv": base / "venv", "python": python, "models": base / "models", "cache": base / "cache",
            "state": base / "install.json", "log": base / "install.log"}


# ---------------------------------------------------------------- this computer

def graphics():
    """(name, memory in MB) of the NVIDIA card, or None."""
    if sys.platform == "darwin":
        return None
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL, creationflags=HIDDEN)
        cards = [line.rsplit(",", 1) for line in r.stdout.splitlines() if "," in line]
        if r.returncode == 0 and cards:
            name, memory = cards[0]  # the one that will be used
            return name.strip(), int(float(memory))
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return None


def memory():
    """Megabytes of RAM, or 0 when unknown."""
    try:
        if audio.WINDOWS:
            data = (ctypes.c_ulonglong * 8)()  # MEMORYSTATUSEX: two 32-bit fields, then seven of 64
            ctypes.cast(data, ctypes.POINTER(ctypes.c_ulong))[0] = ctypes.sizeof(data)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(data))
            return data[1] // 2 ** 20
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") // 2 ** 20
    except (OSError, ValueError, AttributeError):
        return 0


def computer():
    return {"gpu": graphics(), "cores": os.cpu_count() or 1, "memory": memory()}


def recommended(pc):
    """The best model that this computer runs in a reasonable time."""
    if pc["gpu"] and pc["gpu"][1] >= 3900:
        return "large-v3"
    return "distil-large-v3" if pc["cores"] >= 8 and pc["memory"] >= 7500 else "small.en"


def sizes(base, model, gpu):
    """Megabytes (still to download, needed on the disk while installing), without what is already there."""
    p = paths(base)
    down = need = 0
    if not (p["models"] / model / "model.bin").exists():
        down = need = MODELS[model][2]
    if not (ready(base) and (ready(base)["gpu_libraries"] or not gpu)):
        for part in [LIBRARIES] + ([GPU_LIBRARIES] if gpu else []):
            down, need = down + part[0], need + part[0] + part[1]
    return down, need


def size(mb):
    return f"{mb / 1000:.1f} GB" if mb >= 1000 else f"{round(mb)} MB"


def used(folder):
    total = 0
    for root, _, files in os.walk(folder):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total / 1e6


# ---------------------------------------------------------------- state

def ready(base):
    """What is installed and works: {"model", "device", "compute", "gpu_libraries", "folder"}, or None."""
    p = paths(base)
    r = (read_json(p["state"]) or {}).get("ready")
    if not r or not p["python"].exists() or not (p["models"] / r["model"] / "model.bin").exists():
        return None
    return {**r, "folder": p["models"] / r["model"], "python": p["python"]}


def state(base):
    """(word, text): the word is ready, installing, failed or missing."""
    s, r = read_json(paths(base)["state"]) or {}, ready(base)
    using = f" (still using {r['model']})" if r else ""
    if s.get("state") == "installing":
        if time.time() - s["at"] < DEAD:
            return "installing", f"installing ({s['percent']}%), {s['model']}: {s['step']}{using}"
        return "failed", f"failed: the installer stopped at {s['percent']}% ({s['step']}). Run speech install again, it continues{using}"
    if s.get("state") == "failed":
        return "failed", f"failed: {s['error']}{using}"
    if r:
        note = f". {r['note']}" if r.get("note") else ""
        return "ready", f"ready ({r['model']}, on the {'graphics card' if r['device'] == 'cuda' else 'processor'}){note}"
    return "missing", "missing"


# ---------------------------------------------------------------- install

class Stop(Exception):
    """A problem to show to the user."""


class Installer:
    def __init__(self, base, model, run, gpu):
        self.p, self.base, self.model, self.run_id, self.gpu = paths(base), base, model, run, gpu
        self.info = {"state": "installing", "run": run, "model": model, "percent": 0, "step": "starting"}
        self.child, self.watch, self.over = None, None, threading.Event()
        self.lock = threading.Lock()

    def save(self, **new):
        with self.lock:
            if self.over.is_set() and "state" not in new:
                return
            now = read_json(self.p["state"]) or {}
            if now.get("run") != self.run_id:  # removed, or another install took over
                if self.child:
                    self.child.kill()
                os._exit(1)
            self.info.update(new, at=time.time())
            write(self.p["state"], json.dumps({"ready": now.get("ready"), **self.info}, ensure_ascii=False))

    def beat(self):
        """Every two seconds: sign of life, and progress by the size of the folder that is growing."""
        while not self.over.wait(2):
            try:
                if self.watch:
                    folders, expected, first, last = self.watch
                    now = first + (last - first) * min(1, sum(map(used, folders)) / expected)
                    self.info["percent"] = max(self.info["percent"], int(now))
                self.save()
            except OSError:
                pass  # tried again in two seconds

    def step(self, text, percent, watch=None):
        self.watch = watch
        self.save(step=text, percent=max(self.info["percent"], int(percent)))

    def run(self, cmd, **env):
        """Runs a program; its output goes to the log. The last lines come back with the exit code."""
        cache = self.p["cache"]
        for d in (cache / "tmp", cache / "pip", cache / "hf"):
            d.mkdir(parents=True, exist_ok=True)
        keep = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "HF_TOKEN", "HUGGING_FACE_HUB_TOKEN")}
        # nothing outside our folder, no telemetry, and no account of the user
        keep.update(TMP=str(cache / "tmp"), TEMP=str(cache / "tmp"), TMPDIR=str(cache / "tmp"), PIP_CACHE_DIR=str(cache / "pip"),
                    HF_HOME=str(cache / "hf"), HF_HUB_DISABLE_TELEMETRY="1", DO_NOT_TRACK="1", HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
                    HF_HUB_DISABLE_XET="1", HF_HUB_DISABLE_PROGRESS_BARS="1", PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_INPUT="1",
                    PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", **env)
        with self.p["log"].open("ab") as log:
            log.write(f"\n--- {' '.join(map(str, cmd[1:5]))[:200]}\n".encode())
            log.flush()
            begin = log.tell()
            self.child = subprocess.Popen(list(map(str, cmd)), stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                          env=keep, cwd=str(self.p["base"]), creationflags=HIDDEN)
            code = self.child.wait()
        with self.p["log"].open("rb") as log:
            log.seek(begin)
            tail = [x.strip() for x in log.read().decode("utf-8", "replace").splitlines() if x.strip()]
        return code, tail

    def python(self, *args, **env):
        return self.run([self.p["python"], *args], **env)

    def install(self):
        # share of the bar: libraries, then model
        libs = LIBRARIES[0] + (GPU_LIBRARIES[0] if self.gpu else 0)
        disk = LIBRARIES[1] + (GPU_LIBRARIES[1] if self.gpu else 0)
        split = 4 + 88 * libs / (libs + MODELS[self.model][2])

        if not self.p["python"].exists() or self.python("-c", "import pip")[0]:
            self.step("creating the Python environment", 1)
            shutil.rmtree(self.p["venv"], ignore_errors=True)
            code, tail = self.run([sys.executable, "-m", "venv", self.p["venv"]])
            if code:
                raise Stop("Python could not create the environment. " + ("On Debian or Ubuntu run: sudo apt install python3-venv"
                           if sys.platform.startswith("linux") else reason(tail)))
        wanted = ["faster-whisper>=1.1,<2", "huggingface-hub>=0.24,<2"]
        wanted += ["nvidia-cublas-cu12", "nvidia-cudnn-cu12>=9,<10"] if self.gpu else []
        wanted += [] if audio.WINDOWS else ["sounddevice>=0.5,<1"]
        self.step("downloading and installing the speech library", 4, ([self.p["cache"], self.p["venv"]], libs + disk, 4, split))
        # the first try can meet a network problem; what was downloaded is reused
        for n in range(3):
            code, tail = self.python("-m", "pip", "install", "--only-binary", ":all:", *wanted)
            if not code:
                break
            time.sleep(3 * n)
        else:
            raise Stop("the speech library was not installed. " + reason(tail))

        repo, version, mb = MODELS[self.model]
        folder = self.p["models"] / self.model
        self.step("downloading the model", split, ([folder], mb, split, 94))
        code_text = ("import sys; from huggingface_hub import snapshot_download as get; "
                     "get(sys.argv[1], revision=sys.argv[2], local_dir=sys.argv[3], allow_patterns=sys.argv[4:], token=False)")
        for n in range(4):
            code, tail = self.python("-c", code_text, repo, version, folder, *FILES)
            if not code:
                break
            time.sleep(3 * n)
        else:
            raise Stop("the model was not downloaded. " + reason(tail))

        self.step("testing the model", 95)
        tries = ([("cuda", "int8_float16"), ("cuda", "int8")] if self.gpu else []) + [("cpu", "int8")]
        for device, compute in tries:
            code, tail = self.python("-B", Path(__file__).with_name("pronounce.py"), "--check", folder, device, compute,
                                     HF_HUB_OFFLINE="1")
            if not code:
                break
        else:
            raise Stop("the model was installed but does not run. " + reason(tail))
        note = ""
        if self.gpu and device == "cpu":
            note = "The graphics card could not be used, so measuring is slower"
            if MODELS[self.model][2] > 1000:
                note += ". If it takes too long: speech install --model small.en"
        if not audio.WINDOWS:
            code, tail = self.python("-c", "import sounddevice")
            if code:
                note = "The microphone library is missing. On Debian or Ubuntu run: sudo apt install libportaudio2"
        self.step("cleaning up", 98)
        shutil.rmtree(self.p["cache"], ignore_errors=True)
        with self.lock:
            now = read_json(self.p["state"]) or {}
            if now.get("run") == self.run_id:
                done = {"model": self.model, "device": device, "compute": compute, "gpu_libraries": self.gpu, "note": note}
                self.over.set()
                write(self.p["state"], json.dumps({"state": "ready", "run": self.run_id, "at": time.time(), "ready": done}))
                old = (now.get("ready") or {}).get("model")
                if old and old != self.model:  # only one model is used, and they are big
                    shutil.rmtree(self.p["models"] / old, ignore_errors=True)

    def work(self):
        threading.Thread(target=self.beat, daemon=True).start()
        try:
            self.install()
        except Exception as e:
            self.over.set()
            self.watch = None
            self.save(state="failed", error=str(e) if isinstance(e, Stop) else f"{type(e).__name__}: {e}")


def reason(tail):
    """The most useful line of a failed program."""
    text = next((x for x in reversed(tail) if x.lower().startswith("error")), tail[-1] if tail else "no message")
    if any(x in " ".join(tail) for x in ("No matching distribution", "Could not find a version")):
        text += f" There may be no package yet for Python {platform.python_version()} on {platform.machine()}; try Python 3.12"
    return f"Reason: {text[:400]}"


def describe(base, model, gpu):
    down, need = sizes(base, model, gpu)
    free = shutil.disk_usage(base).free / 1e6
    return down, need, free


# ---------------------------------------------------------------- commands. They print, and return the exit code

def check(base, model=None):
    pc, p = computer(), paths(base)
    best = recommended(pc)
    model = model if model in MODELS else best
    gpu = bool(pc["gpu"])
    down, need, free = describe(base, model, gpu)
    print(f"graphics card: {'%s, %s of memory' % (pc['gpu'][0], size(pc['gpu'][1])) if gpu else 'no NVIDIA card, the processor will be used'}")
    print(f"processor: {pc['cores']} threads. Memory: {size(pc['memory']) if pc['memory'] else 'unknown'}")
    print(f"recommended model: {best}")
    print(f"model: {model}, {'found in' if (p['models'] / model / 'model.bin').exists() else 'not found in'} {p['models']}")
    print(f"to download: {'about ' + size(down) if down else 'nothing'}. Free space needed: about {size(need)}. Free now: {size(free)}")
    print(f"speech model: {state(base)[1]}")
    if state(base)[0] in ("missing", "failed"):
        print("to download it: speech install" + (f" --model {model}" if model != best else ""))
    print("other models: " + ", ".join(f"{m} ({size(v[2])})" for m, v in MODELS.items()))
    return 0


def install(base, model=None, cpu=False):
    word, text = state(base)
    if word == "installing":
        print(f"SPEECH: {text}")
        return 0
    pc = computer()
    model = model or recommended(pc)
    if model not in MODELS:
        print(f"Unknown model: {model}. Choose one of: {', '.join(MODELS)}")
        return 1
    gpu = bool(pc["gpu"]) and not cpu
    down, need, free = describe(base, model, gpu)
    if free < need + 500:
        print(f"Not enough free space in {base}: {size(need + 500)} needed, {size(free)} free. "
              "Free some space, choose a smaller model (--model small.en) or another folder.")
        return 1
    p, run = paths(base), uuid.uuid4().hex
    p["base"].mkdir(parents=True, exist_ok=True)
    write(p["state"], json.dumps({"ready": (read_json(p["state"]) or {}).get("ready"), "state": "installing", "run": run,
                                  "model": model, "percent": 0, "step": "starting", "at": time.time()}))
    audio.launch(["_install", "--model", model, "--run", run] + (["--cpu"] if not gpu else []))
    print(f"SPEECH: installing {model} in the background, for the {'graphics card' if gpu else 'processor'}. "
          f"To download: about {size(down)}.\nFolder: {p['base']}\nProgress: speech status")
    return 0


def status(base, wait=0):
    end = time.time() + wait
    while state(base)[0] == "installing" and time.time() < end:
        time.sleep(1)
    print(f"SPEECH: {state(base)[1]}")
    return 0


def remove_all(base):
    p = paths(base)
    if not p["base"].exists():
        print("SPEECH: missing, there is nothing to remove")
        return 0
    if state(base)[0] == "installing":  # the installer stops by itself when it sees this
        write(p["state"], json.dumps({"state": "removing", "run": ""}))
        time.sleep(5)
    freed = used(p["base"])
    for _ in range(10):
        shutil.rmtree(p["base"], ignore_errors=True)
        if not p["base"].exists():
            print(f"SPEECH: removed, {size(freed)} freed. Pronunciation is not measured until it is installed again")
            return 0
        time.sleep(1)
    print(f"Some files are in use and could not be deleted: {p['base']}. Try again in a minute.")
    return 1
