"""The user's preferences: where they are kept, how they are read and changed. Standard library only.

They live in $ETI_HOME/config.json (default ~/.english-tech-interview), never inside the skill folder.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

DEFAULTS = {"version": 1, "name": "", "topics": ["default"], "technologies": [], "job": "",
            "reports_dir": "", "pronunciation": False, "speech_model": "", "microphone": ""}
HIDDEN = 0x08000000 if sys.platform == "win32" else 0  # Windows: no console window

# what people say -> a word or expression that is part of an area name in scenarios.json
SYNONYMS = {
    "system design": "system design, design de sistemas, desenho de sistemas, projeto de sistemas",
    "software architecture": "arquitetura de software, arquitetura, architecture, software architect, microservices, "
                             "microsservicos, microservicos, design patterns, clean architecture, ddd",
    "solutions architecture": "arquitetura de solucoes, arquitetura de solucao, solution architecture, solutions architect, solucoes",
    "scalability": "escalabilidade, performance, desempenho, scaling, alta escala",
    "backend": "back-end, back end, apis, api, desenvolvimento backend, servidor",
    "frontend": "front-end, front end, desenvolvimento frontend, web, ui",
    "mobile": "android, ios, desenvolvimento mobile, aplicativos, celular",
    "programming": "programacao, fundamentos de programacao, logica de programacao, algorithms, algoritmos, "
                   "estrutura de dados, estruturas de dados, data structures, coding",
    "cloud": "nuvem, computacao em nuvem, cloud computing, aws, azure, gcp, google cloud",
    "devops": "ci/cd, cicd, ci cd, ci, cd, sre, confiabilidade, reliability, observability, observabilidade, "
              "kubernetes, docker, containers, integracao continua, entrega continua",
    "infrastructure": "infra, infraestrutura, redes, rede, network, networks, networking, servidores, infraestrutura e redes",
    "it operations": "ti, it, suporte, suporte de ti, suporte tecnico, support, it support, help desk, helpdesk, service desk, operacoes",
    "databases": "banco de dados, bancos de dados, database, sql, nosql, bd, dba",
    "data engineering": "engenharia de dados, etl, pipelines de dados, big data",
    "data architecture": "arquitetura de dados",
    "ai": "ia, inteligencia artificial, artificial intelligence, engenharia de ia, ai engineering, llm, llms, rag, mcp, "
          "agents, ai agents, agentes, agentes de ia, skills, machine learning, ml, genai, ia generativa, generative ai",
    "security": "seguranca, seguranca da informacao, ciberseguranca, cybersecurity, appsec, devsecops, infosec",
    "testing": "testes, teste, qa, qualidade, quality, tests, test automation, automacao de testes, testes automatizados",
    "leadership": "lideranca, lideranca tecnica, tech lead, gestao, management, engineering manager, gestao de pessoas",
}
EVERYTHING = {"", "all", "todas", "todos", "tudo", "default", "padrao", "everything", "any", "automatic", "automatico", "geral"}


def write(path, text):
    """All or nothing: nobody ever reads half a file."""
    path = Path(path)
    handle, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as f:
            f.write(text)
        for n in range(20):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:  # Windows: someone is reading it right now
                if n == 19:
                    raise
                time.sleep(.05)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def home():
    return Path(os.environ.get("ETI_HOME") or Path.home() / ".english-tech-interview").expanduser()


def config_file():
    return home() / "config.json"


def load():
    """The preferences, or None when the setup was never done (or the file is damaged)."""
    cfg = read_json(config_file())
    if not isinstance(cfg, dict) or not cfg.get("reports_dir"):
        return None
    return {**DEFAULTS, **cfg}


def save(cfg):
    home().mkdir(parents=True, exist_ok=True)
    write(config_file(), json.dumps(cfg, indent=2, ensure_ascii=False))


def profile(cfg):
    cfg = cfg or DEFAULTS
    return {"name": cfg["name"], "topics": cfg["topics"], "technologies": cfg["technologies"]}


# ---------------------------------------------------------------- name

def known_name():
    """The first name this computer already shows for the user. Never looks into token or credential files."""
    base = os.environ.get("CLAUDE_CONFIG_DIR")
    state = read_json(Path(base or Path.home()) / ".claude.json")
    account = state.get("oauthAccount") if isinstance(state, dict) else None
    name = account.get("displayName") if isinstance(account, dict) else None
    if not isinstance(name, str) or not name.strip():
        try:
            name = subprocess.run(["git", "config", "--global", "user.name"], capture_output=True, timeout=5,
                                  stdin=subprocess.DEVNULL, creationflags=HIDDEN).stdout.decode("utf-8", "replace")
        except (OSError, subprocess.SubprocessError):
            name = ""
    return (name.split() or [""])[0]


# ---------------------------------------------------------------- topics

def simple(text):
    """Lower case, no accents, single spaces."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", text).strip(" .\"'")


def split(text):
    """ "A; B" or "A, B" -> ["A", "B"], without repeats."""
    out = {}
    for part in re.split(r"[;\n]" if ";" in text else r"[,\n]", text):
        part = re.sub(r"\s+", " ", part).strip()
        if part:
            out.setdefault(part.lower(), part)
    return list(out.values())


def find_area(topic, areas):
    """The area of scenarios.json that the user means, or None."""
    want = simple(topic)
    for a in areas:
        if simple(a) == want:
            return a
    for key, names in SYNONYMS.items():
        if want == key or want in names.split(", "):
            return next((a for a in areas if re.search(rf"\b{re.escape(key)}\b", simple(a))), None)
    # part of a name, such as "reliability"
    found = [a for a in areas if len(want) > 3 and re.search(rf"\b{re.escape(want)}\b", simple(a))]
    return found[0] if len(found) == 1 else None


def topics(text, areas):
    """Area names, plus what the user wrote for topics that match no area. Everything: ["default"]."""
    given = split(text)
    if not given or any(simple(t) in EVERYTHING for t in given):
        return ["default"]
    return list(dict.fromkeys(find_area(t, areas) or t for t in given))


def divide(chosen, areas):
    """(areas of the bank, free topics)."""
    return [t for t in chosen if t in areas], [t for t in chosen if t not in areas and t != "default"]


# ---------------------------------------------------------------- folder

def suggested_folder():
    docs = Path.home() / "Documents"
    return (docs if docs.is_dir() else Path.home()) / "English interviews"


def folder(text):
    """Creates the reports folder and checks that files can be written there. ValueError says what is wrong."""
    path = Path(os.path.expandvars(text.strip().strip('"'))).expanduser()
    if not path.is_absolute():
        raise ValueError(f"Use the full path of the folder, not \"{text}\".")
    path = Path(os.path.normpath(path))
    try:
        path.mkdir(parents=True, exist_ok=True)
        handle, probe = tempfile.mkstemp(prefix=".eti-", dir=str(path))
        os.close(handle)
        os.unlink(probe)
    except OSError as e:
        raise ValueError(f"This folder cannot be used: {path}\nReason: {e.strerror or e}. Choose another one.")
    return path


def synced(path):
    """The name of the cloud service that seems to copy this folder, or None."""
    text = str(path).lower()
    for mark, name in (("onedrive", "OneDrive"), ("dropbox", "Dropbox"), ("google drive", "Google Drive"),
                       ("googledrive", "Google Drive"), ("mobile documents", "iCloud"), ("icloud", "iCloud")):
        if mark in text:
            return name
    return None
