"""Reads what was said from the session logs of the coding agents. Standard library only, read only.

Each host has `logs(begin)` (files that may hold the session), `started(path, iid)` (the time when `start` printed
the id there, or None) and `rows(path, iid)`: everything said since then as (role, text, time, origin), in order.
role: "C" candidate, "I" interviewer. origin: "voice", "message from voice" or "message".
"""
import json
import os
import re
from datetime import datetime
from pathlib import Path

NOISE = re.compile(r"<(system-reminder|command-[a-z]+|local-command-[a-z]+|task-notification)\b[^>]*>.*?</\1>", re.S)
VOICE_LINE = re.compile(r"^(User|Claude) \(voice\):\s*(.*)", re.S)
VOICE_NOTE = "came from a voice call"


def clean(text):
    text = NOISE.sub(" ", text)
    text = re.sub(r"</?[a-zA-Z][^>]*>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def stamp(ts):
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp() if ts else None
    except ValueError:
        return None


def norm(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def recent(files, begin):
    for p in files:
        try:
            if p.stat().st_mtime >= begin - 5:
                yield p
        except OSError:
            pass


def lines(path):
    with path.open(encoding="utf-8", errors="ignore") as f:
        yield from f


def records(path):
    for line in lines(path):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if isinstance(d, dict):
            yield d


def texts(content):
    """The text of a message: a string, one part, or a list of parts."""
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        content = [content]
    return " ".join(p if isinstance(p, str) else p.get("text") or "" for p in content or []
                    if isinstance(p, str) or (isinstance(p, dict) and not p.get("thought")))


def report_call(iid):
    """The command that ends the interview, also when its words are in a list."""
    return re.compile(r"transcript[\W_]+id\W+" + re.escape(iid))


class Claude:
    """Claude Code. In a voice call every spoken line is stored as a "voice_call_talk" row. The normal user messages
    are not enough: when the candidate pauses, only the last piece of the answer is sent as a message."""

    @staticmethod
    def logs(begin):
        root = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
        return recent(root.glob("*/*.jsonl"), begin)

    @staticmethod
    def started(path, iid):
        for line in lines(path):
            if iid in line and '"tool_result"' in line:
                return stamp(json.loads(line).get("timestamp")) or 0
        return None

    @staticmethod
    def rows(path, iid):
        rows, active = [], False
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not active:
                active = iid in line and '"tool_result"' in line
                continue
            if f"transcript --id {iid}" in line and '"assistant"' in line:
                break  # the report started here, what comes later is not part of the interview
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("subtype") == "voice_call_talk":
                for part in str(d.get("content") or "").split("\n"):
                    m = VOICE_LINE.match(part.strip())
                    if m and clean(m[2]):
                        rows.append(("C" if m[1] == "User" else "I", clean(m[2]), d.get("timestamp"), "voice"))
                continue
            if d.get("isMeta") or d.get("isSidechain") or d.get("isCompactSummary"):
                continue
            role, content = d.get("type"), (d.get("message") or {}).get("content")
            att = d.get("attachment") or {}
            if role == "attachment" and att.get("type") == "queued_command":
                # something said while Claude was still busy; notifications also arrive this way
                if att.get("commandMode") not in (None, "prompt"):
                    continue
                role, content = "user", att.get("prompt")
            if role not in ("user", "assistant") or not content:
                continue
            if isinstance(content, list):
                content = " ".join(b.get("text", "") for b in content if b.get("type") == "text")
            if "task-notification" in str(d.get("origin")):
                continue
            origin = "message from voice" if VOICE_NOTE in content else "message"
            text = clean(content)
            if text:
                rows.append(("C" if role == "user" else "I", text, d.get("timestamp"), origin))

        spoken = {r: norm(" ".join(x[1] for x in rows if x[0] == r and x[3] == "voice")) for r in "CI"}
        if not spoken["C"] and not spoken["I"]:
            return rows
        kept = []
        for n, (role, text, ts, origin) in enumerate(rows):
            if origin != "voice":
                if role == "C" and norm(text) in spoken["C"]:
                    continue  # already there, in full, as spoken lines
                if role == "I":
                    # the call says Claude's text aloud, sometimes with other words: keep what was really heard
                    mine = set(norm(text).split())
                    near = [set(norm(x[1]).split()) for x in rows[max(0, n - 6):n + 12] if x[0] == "I" and x[3] == "voice"]
                    if any(len(mine & w) >= .6 * len(mine) for w in near):
                        continue
            kept.append((role, text, ts, origin))
        return kept


class Codex:
    """Codex CLI. The same message may be stored in more than one way, depending on the version:
    as a finished item, as an event, and as what was sent to the model (which also carries hidden context)."""

    @staticmethod
    def logs(begin):
        root = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        return recent((root / "sessions").glob("*/*/*/rollout-*.jsonl"), begin)

    @staticmethod
    def printed(d, iid):
        p = d.get("payload")
        return isinstance(p, dict) and str(p.get("type")).endswith("_output") and iid in json.dumps(p)

    @staticmethod
    def started(path, iid):
        for line in lines(path):
            if iid in line:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if isinstance(d, dict) and Codex.printed(d, iid):
                    return stamp(d.get("timestamp")) or 0
        return None

    @staticmethod
    def hidden(p):
        """Context that Codex adds in the user's name."""
        kinds = (p.get("internal_chat_message_metadata_passthrough") or {}).get("content_item_kinds")
        if kinds:
            return "user.text" not in kinds
        return bool(re.match(r"\s*(<[a-z_]+>|# AGENTS\.md)", texts(p.get("content"))))

    @staticmethod
    def rows(path, iid):
        ways, active, end = {"item": [], "event": [], "sent": []}, False, report_call(iid)
        for d in records(path):
            p = d.get("payload")
            if not isinstance(p, dict):
                continue
            if not active:
                active = Codex.printed(d, iid)
                continue
            kind = str(p.get("type"))
            if d.get("type") == "response_item" and kind.endswith("_call") and end.search(json.dumps(p).replace("\\", "")):
                break
            role = way = None
            if kind == "item_completed" and isinstance(p.get("item"), dict):
                role = {"UserMessage": "C", "AgentMessage": "I"}.get(p["item"].get("type"))
                way, text = "item", texts(p["item"].get("content"))
            elif kind in ("user_message", "agent_message"):
                role, way, text = ("C" if kind[0] == "u" else "I"), "event", str(p.get("message") or "")
            elif kind == "message" and d.get("type") == "response_item" and not (p.get("role") == "user" and Codex.hidden(p)):
                role, way, text = {"user": "C", "assistant": "I"}.get(p.get("role")), "sent", texts(p.get("content"))
            if role:
                # editors put their own context before the message
                text = clean(text.split("## My request for Codex:")[-1])
                if text:
                    ways[way].append((role, text, d.get("timestamp"), "message"))
        # one way only for each side: the first that has it
        best = {r: next((w for w in ways if any(x[0] == r for x in ways[w])), None) for r in "CI"}
        if best["C"] == best["I"]:
            return ways.get(best["C"], [])
        return sorted((x for r in "CI" for x in ways.get(best[r], []) if x[0] == r), key=lambda x: stamp(x[2]) or 0)


class Gemini:
    """Gemini CLI. Today a .jsonl with one message for each line, repeated when it changes; before, one .json.
    Messages that Gemini later drops from its memory are kept here, because they were said."""

    @staticmethod
    def logs(begin):
        root = Path(os.environ.get("GEMINI_CLI_HOME") or Path.home()) / ".gemini" / "tmp"
        return recent((p for end in ("json", "jsonl") for p in root.glob(f"*/chats/*.{end}")), begin)

    @staticmethod
    def messages(path):
        """All versions of all messages, in order."""
        if path.suffix == ".json":
            try:
                found = [json.loads(path.read_text(encoding="utf-8", errors="ignore"))]
            except (OSError, ValueError):
                found = []
        else:
            found = records(path)
        for d in found:
            if not isinstance(d, dict):
                continue
            group = d if "messages" in d else d.get("$set") if isinstance(d.get("$set"), dict) else None
            for m in (group.get("messages") or []) if group else [d]:
                if isinstance(m, dict) and m.get("id") and m.get("type"):
                    yield m

    @staticmethod
    def tools(m, key):
        return json.dumps([t.get(key) for t in m.get("toolCalls") or [] if isinstance(t, dict)])

    @staticmethod
    def started(path, iid):
        try:
            if iid not in path.read_text(encoding="utf-8", errors="ignore"):
                return None
        except OSError:
            return None
        for m in Gemini.messages(path):
            if iid in Gemini.tools(m, "result"):
                return stamp(m.get("timestamp")) or 0
        return None

    @staticmethod
    def rows(path, iid):
        said, first, last, end = {}, None, None, report_call(iid)
        for m in Gemini.messages(path):
            said.setdefault(m["id"], []).append(m)
            if first is None and iid in Gemini.tools(m, "result"):
                first = m["id"]
            if last is None and end.search(Gemini.tools(m, "args").replace("\\", "")):
                last = m["id"]
        out, active = [], False
        for key, versions in said.items():
            if key == last:
                break
            if not active:
                active = key == first
                continue
            role = {"user": "C", "gemini": "I"}.get(versions[0]["type"])
            if not role:
                continue
            raw = max((texts(m.get("displayContent") or m.get("content")) for m in versions), key=len)
            if re.match(r"\s*<(session_context|state_snapshot|hook_context)", raw):
                continue
            text = clean(raw)
            if text:
                out.append((role, text, versions[0].get("timestamp"), "message"))
        return out


HOSTS = {"Claude Code": Claude, "Codex CLI": Codex, "Gemini CLI": Gemini}


def find(iid):
    """(host, path) of the session where `start` printed this id, or None. Other sessions may only mention it."""
    begin = datetime.strptime(iid, "eti-%Y%m%d-%H%M%S").timestamp()
    best = None
    for name, host in HOSTS.items():
        for path in host.logs(begin):
            try:
                at = host.started(path, iid)
            except (OSError, ValueError, AttributeError):
                continue
            if at is not None and (best is None or abs(at - begin) < best[0]):
                best = (abs(at - begin), name, path)
    return best[1:] if best else None


def find_log(iid):
    found = find(iid)
    return found[1] if found else None


def read(iid):
    found = find(iid)
    return HOSTS[found[0]].rows(found[1], iid) if found else []


# ---------------------------------------------------------------- transcript written by the agent

def parse_turns(text):
    """Turns from JSON [{"id": "I1", "text": "..."}] or from lines "I: ..." and "C: ...". ValueError says what is wrong."""
    pairs = []
    try:
        data = json.loads(text)
    except ValueError:
        for line in text.splitlines():
            m = re.match(r"\s*\**([IC])\d*\**\s*:\**\s*(.*)", line)
            if m:
                pairs.append([m[1], m[2]])
            elif pairs and line.strip():
                pairs[-1][1] += " " + line.strip()
    else:
        data = data.get("transcript") if isinstance(data, dict) else data
        if not isinstance(data, list) or not all(
                isinstance(t, dict) and re.match(r"[IC]\d*$", str(t.get("id"))) and isinstance(t.get("text"), str) for t in data):
            raise ValueError("each turn needs \"id\" (I1, C1, I2...) and \"text\"")
        ids = [t["id"] for t in data]
        if len(set(ids)) == len(ids) and all(len(i) > 1 for i in ids) and any(i[0] == "C" for i in ids):  # good ids: keep them, they may be quoted already
            return [{"id": t["id"], "text": clean(t["text"]), "rebuilt": True} for t in data if clean(t["text"])]
        pairs = [[t["id"][0], t["text"]] for t in data]
    turns, count = [], {"I": 0, "C": 0}
    for role, said in pairs:
        said = clean(said)
        if not said:
            continue
        if turns and turns[-1]["id"][0] == role:
            turns[-1]["text"] += " " + said
        else:
            count[role] += 1
            turns.append({"id": f"{role}{count[role]}", "text": said, "rebuilt": True})
    if not count["C"]:
        raise ValueError("there is nothing said by the candidate; start each line with \"I:\" (interviewer) or \"C:\" (candidate)")
    return turns
