"""english-tech-interview: start an interview, read its transcript, build the reports.

Standard library only. First run: status, then setup, then speech install if pronunciation is wanted.
Commands: status | setup | speech | start | transcript | pronunciation | discard | cleanup | build | index | mic | config
"""
import argparse
import importlib.util
import json
import os
import random
import re
import subprocess
import sys
import threading
import time
import webbrowser
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio  # noqa: E402
import hosts  # noqa: E402
import pages  # noqa: E402
import setup  # noqa: E402
import speech  # noqa: E402
from setup import read_json, write  # noqa: E402

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")

SKILL = Path(__file__).resolve().parent.parent
PREFIX = "english-tech-interview-"
PAGES = "interviews"  # folder of the reports, next to index.html
LEVELS = {"A1": 1, "A2": 2, "A2+": 2.5, "B1": 3, "B1+": 3.5, "B2": 4, "B2+": 4.5, "C1": 5, "C2": 6}
ASPECTS = ["range", "accuracy", "fluency", "interaction", "coherence"]
DIMENSIONS = ["requirements", "design", "tradeoffs", "depth", "scale_reliability", "operations", "structure"]
KINDS = ["grammar", "vocabulary", "unclear", "natural"]
PATTERNS = ["verb tense", "verb form", "agreement", "article", "preposition", "word order", "missing subject",
            "plural or countable", "pronoun", "question form", "comparative", "false friend", "word choice",
            "collocation", "literal translation", "sentence structure", "connector", "other"]
Q_KINDS = ["intro", "experience", "concept", "case", "behavioral"]
# chance of each, in percent. The voice call has only these four accents, and no American woman
ACCENTS = {"American": 50, "British": 24, "Canadian": 13, "French": 13}
MIN_WORDS = 150  # below this the level is only provisional


def config():
    """The preferences. Without them no command can work, except status and setup."""
    cfg = setup.load()
    if not cfg:
        sys.exit("SETUP: needed\nAsk the user for the preferences and run setup first (see status).")
    return cfg


def reports_dir():
    path = Path(config()["reports_dir"])
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        sys.exit(f"The reports folder cannot be reached: {path} ({e.strerror or e}). To choose another one: setup --folder PATH")
    return path


def pages_dir():
    path = reports_dir() / PAGES
    path.mkdir(exist_ok=True)
    return path


def work_dir():
    path = reports_dir() / ".work"
    path.mkdir(exist_ok=True)
    return path


def bank():
    return json.loads((SKILL / "assets" / "scenarios.json").read_text(encoding="utf-8"))


def all_areas():
    return list(dict.fromkeys(s["area"] for s in bank()["scenarios"]))


def show(path):
    if not os.environ.get("ETI_NO_OPEN"):  # set in automated tests
        webbrowser.open(path.as_uri())


# ---------------------------------------------------------------- setup

def preferences(cfg):
    listed = lambda v, empty: "; ".join(v) if v else empty
    everything = cfg["topics"] == ["default"]
    print(f"name: {cfg['name'] or '(none)'}")
    print(f"topics: {'everything (default)' if everything else listed(cfg['topics'], '')}")
    print(f"technologies: {listed(cfg['technologies'], '(none)')}\njob: {cfg['job'] or '(none)'}")
    print(f"reports folder: {cfg['reports_dir']}")
    print(f"pronunciation: {'on' if cfg['pronunciation'] else 'off'}\nmicrophone: {cfg['microphone'] or 'system default'}")


def cmd_status(_):
    cfg = setup.load()
    if not cfg:
        print("SETUP: needed")
        if setup.config_file().exists():
            print(f"note: the preferences file is damaged or incomplete: {setup.config_file()}")
        print(f"name found: {setup.known_name() or '(none)'}\nsuggested folder: {setup.suggested_folder()}")
        print("areas: " + "; ".join(all_areas()))
        return
    print("SETUP: done")
    preferences(cfg)
    folder = Path(cfg["reports_dir"])
    if not folder.is_dir():
        print("note: the reports folder is not there now. If it is on another disk, connect it, or choose another one: setup --folder PATH")
        return
    print(f"speech model: {speech.state(folder)[1]}")
    if (folder / ".work").is_dir():
        audio.sweep(folder / ".work")
    print(f"interviews: {len(list((folder / PAGES).glob(PREFIX + '*.html')))}")


def cmd_setup(a):
    before = setup.load()
    cfg = dict(before or setup.DEFAULTS)
    if not before and not a.folder:
        sys.exit(f"Choose the folder for the reports: setup --folder PATH (suggestion: {setup.suggested_folder()})")
    areas = all_areas()
    if a.name is not None:
        cfg["name"] = re.sub(r"\s+", " ", a.name).strip()
    elif not before:
        cfg["name"] = setup.known_name()
    if a.topics is not None:
        cfg["topics"] = setup.topics(a.topics, areas)
    if a.technologies is not None:
        cfg["technologies"] = setup.split(a.technologies)
    if a.job is not None:
        cfg["job"] = re.sub(r"\s+", " ", a.job).strip()
    if a.microphone is not None:
        cfg["microphone"] = a.microphone.strip()
    if a.pronunciation:
        cfg["pronunciation"] = a.pronunciation == "on"
    if a.folder:
        try:
            cfg["reports_dir"] = str(setup.folder(a.folder))
        except ValueError as e:
            sys.exit(str(e))
    setup.save(cfg)
    if not cfg["pronunciation"] and before and before["pronunciation"]:
        delete_recordings()

    print("SETUP: done")
    preferences(cfg)
    free = setup.divide(cfg["topics"], areas)[1]
    if free:
        print(f"note: no area is called {', '.join(free)}, so the interviewer will build a case about it")
    if before and a.folder and before["reports_dir"] != cfg["reports_dir"]:
        print(f"note: the reports were in {before['reports_dir']}. They were not moved; the history counts only the new folder")
    cloud = setup.synced(cfg["reports_dir"])
    if cloud:
        print(f"note: this folder seems to be copied to {cloud}. The reports" + (", the speech model (some GB) and the temporary audio"
              if cfg["pronunciation"] else "") + " would go there too. Choose another folder if that is not wanted")
    if cfg["pronunciation"]:
        word, text = speech.state(cfg["reports_dir"])
        if word in ("ready", "installing"):
            print(f"speech model: {text}")
        else:
            speech.check(cfg["reports_dir"], cfg["speech_model"] or None)
    done, failed = rebuild_all()
    print(f"pages: {done} reports and the history rebuilt" + (f", {failed} could not be rebuilt and stay as they were" if failed else ""))


def cmd_speech(a):
    cfg, base = config(), reports_dir()
    if a.model and a.action == "install" and a.model in speech.MODELS:
        setup.save({**cfg, "speech_model": a.model})
    model = a.model or cfg["speech_model"] or None
    if a.action == "check":
        sys.exit(speech.check(base, model))
    if a.action == "install":
        code = speech.install(base, model, a.cpu)
        if not code and not cfg["pronunciation"]:
            print("note: pronunciation is off. To use the model: setup --pronunciation on")
        sys.exit(code)
    if a.action == "status":
        sys.exit(speech.status(base, a.wait))
    sys.exit(speech.remove_all(base))


def cmd_install(a):
    speech.Installer(reports_dir(), a.model, a.run, bool(speech.graphics()) and not a.cpu).work()


def load_history():
    """Every report carries its own data, so the folder is the only source of truth."""
    items = []
    for f in sorted(pages_dir().glob(PREFIX + "*.html")):
        m = re.search(r'<script type="application/json" id="interview-data">(.*?)</script>',
                      f.read_text(encoding="utf-8"), re.S)
        try:
            data = json.loads(m.group(1))
            data["file"] = f"{PAGES}/{f.name}"  # as the dashboard links to it
            items.append(data)
        except (AttributeError, ValueError):
            print(f"warning: ignored {f.name}, no readable interview data", file=sys.stderr)
    return sorted(items, key=lambda d: datetime.fromisoformat(d["started_at"]))


# ---------------------------------------------------------------- start

def draw_persona(people, history):
    """The accent by chance. Then, when there is a choice, not the last gender and nobody from the last three interviews."""
    past = [d.get("interviewer") or {} for d in history]
    accent = random.choices(list(ACCENTS), ACCENTS.values())[0]
    pool = [p for p in people if p["accent"] == accent]
    pool = [p for p in pool if p["name"] not in [x.get("name") for x in past[-3:]]] or pool
    last = past[-1].get("gender") if past else None
    return random.choice([p for p in pool if p["gender"] != last] or pool)


def draw_scenario(scenarios, used):
    """Any scenario of the list, avoiding the ones used lately and the last area when there is a choice."""
    titles = {s["title"] for s in scenarios}
    mine = [t for t in used if t in titles]
    keep = min(8, max(1, len(titles) // 3))  # always this many to choose from
    recent = set(mine[-(len(titles) - keep):]) if len(titles) > keep else set()
    pool = [s for s in scenarios if s["title"] not in recent] or scenarios
    last = next((s["area"] for s in scenarios if used and s["title"] == used[-1]), None)
    pool = [s for s in pool if s["area"] != last] or pool
    # draw the area first, so areas with more scenarios are not favoured
    area = random.choice(sorted({s["area"] for s in pool}))
    return random.choice([s for s in pool if s["area"] == area])


def draw_questions(data, areas, scenario, asked):
    """Four questions that do not depend on the candidate's story, from different areas while there are enough."""
    found = [(q["area"], q["question"]) for q in data["quick_problems"] if q["area"] in areas]
    found += [(s["area"], q) for s in data["scenarios"] if s["area"] in areas and s["title"] != scenario["title"]
              for q in s["concepts"] if "about a time" not in q]  # that one is about their past
    found = [g for g in found if g[1] not in asked] or found
    other = [g for g in found if g[0] != scenario["area"]]
    names = sorted({g[0] for g in other})
    drawn = [random.choice([g for g in other if g[0] == x]) for x in random.sample(names, min(4, len(names)))]
    rest = [g for g in dict.fromkeys(found) if g not in drawn]
    return drawn + random.sample(rest, min(4 - len(drawn), len(rest)))


def pending(history):
    """One line about earlier interviews that never got a report, said only once."""
    done, new = {d.get("id") for d in history}, []
    for f in sorted(work_dir().glob("eti-*.meta.json")):
        meta = read_json(f)
        if meta and meta.get("id") not in done and not meta.get("closed"):
            new.append(meta)
            write(f, json.dumps({**meta, "closed": "noticed"}, ensure_ascii=False))
    if not new:
        return None
    last = new[-1]
    more = f" (and {len(new) - 1} more)" if len(new) > 1 else ""
    return f"the interview of {last['started_at'][:16].replace('T', ' ')} has no report{more}. It can still be made from the conversation, id {last['id']}"


def cmd_start(_):
    cfg, data = config(), bank()
    if outdated():
        rebuild_index()
    history = load_history()
    chosen, free = setup.divide(cfg["topics"], all_areas())
    used = [d.get("scenario") for d in history if d.get("scenario")]
    scenario = draw_scenario([s for s in data["scenarios"] if not chosen or s["area"] in chosen], used)
    persona = draw_persona(data["personas"], history)

    drawn = draw_questions(data, chosen or all_areas(), scenario, {q for d in history for q in d.get("drawn", [])})
    # real interviews start with what the candidate has done; what comes next varies
    order = random.choice(["experience, case, technology questions", "experience, technology questions, case",
                           "experience, one technology question, case, more technology questions"])

    now = datetime.now().astimezone()
    iid = now.strftime("eti-%Y%m%d-%H%M%S")
    meta = {"id": iid, "started_at": now.isoformat(timespec="seconds"), "scenario": scenario["title"],
            "area": scenario["area"], "drawn": [q for _, q in drawn], "interviewer": {k: persona[k] for k in ("name", "role", "gender", "accent")},
            "focus": {"topics": cfg["topics"], "technologies": cfg["technologies"]}}
    notes = [n for n in (delete_recordings(), pending(history)) if n]
    write(work_dir() / f"{iid}.meta.json", json.dumps(meta, ensure_ascii=False))

    recording = start_recording(iid)

    print(f"interview id: {iid}")
    if cfg["name"]:
        print(f"candidate: {cfg['name']}")
    print(f"recording: {recording}")
    print(f"work file: {work_dir() / (iid + '.json')}")
    if notes:
        print("note: " + ". ".join(n[0].upper() + n[1:] for n in notes))
    print("\nYOUR PERSONA\n" + "\n".join(f"  {k}: {v}" for k, v in persona.items()))
    article = "an" if persona["accent"] == "American" else "a"
    print(f"  voice to offer: {article} {persona['accent']} {persona['gender']} voice")
    print("\nFOCUS (chosen by the candidate)")
    print(f"  topics: {', '.join(chosen) if chosen else 'none of the areas in the list' if free else 'everything'}")
    if free:
        print(f"  free topics: {', '.join(free)}")
        print("    No scenario was written for these. " + ("Bring them into the case and the questions." if chosen else
              "Build the case about them, with the drawn scenario only as a model of the shape."))
    if cfg["technologies"]:
        print(f"  technologies: {', '.join(cfg['technologies'])}")
        print("    Bring them into the case when they fit, and ask at least one technology question about one of them.")
    if cfg["job"]:
        print(f"  target job: {cfg['job']}\n    Choose the angle and the depth that this job would ask for.")
    print("\nDRAWN SCENARIO (for random mode)")
    for k, v in scenario.items():
        print(f"  {k}: {' | '.join(v) if isinstance(v, list) else v}")
    print("\nORDER AFTER THE INTRODUCTION: " + order)
    print("TECHNOLOGY QUESTIONS (ask at least two)\n" + "\n".join(f"  {a}: {q}" for a, q in drawn))
    print("\nAREAS: " + ", ".join(sorted(all_areas())))
    if history:
        print("\nRECENT TOPICS (avoid repeating): " + " | ".join(pages.say(d["title"], "en") for d in history[-6:]))
        pats = Counter(c["pattern"] for d in history[-5:] for c in d["english"]["corrections"]
                       if not c.get("maybe_stt"))
        print("RECURRING MISTAKES: " + (", ".join(p for p, _ in pats.most_common(4)) or "none yet"))
    else:
        print("\nThis is the first interview. No history yet.")


# ---------------------------------------------------------------- pronunciation

def delete_recordings():
    """Deletes the audio of all interviews, except one that is being measured now. Returns what was done, or None."""
    work, count, stuck, busy = work_dir(), 0, [], False
    for iid in audio.recordings(work):
        if audio.measuring(work, iid):
            busy = True
            continue
        count += audio.paths(work, iid)["pcm"].exists()
        if not audio.discard(work, iid):
            stuck.append(str(audio.paths(work, iid)["pcm"]))
    said = []
    if count > len(stuck):
        said.append(f"audio of {count - len(stuck)} earlier interview{'s' if count - len(stuck) > 1 else ''} was found and deleted")
    if stuck:
        said.append(f"this audio is in use and could not be deleted: {', '.join(stuck)}")
    if busy:
        said.append("another interview is being measured now, its audio is deleted right after")
    return ". ".join(said) or None


def start_recording(iid):
    cfg = config()
    if not cfg["pronunciation"]:
        return "off, no pronunciation in this report"
    if os.environ.get("ETI_NO_OPEN") and not os.environ.get("ETI_AUDIO_SOURCE"):  # automated tests never use the microphone
        return "off, this is a test"
    model = speech.ready(reports_dir())
    if not model:
        return f"off, the speech model is not ready: {speech.state(reports_dir())[1]}"
    audio.launch(["_record", "--id", iid], None if audio.WINDOWS else model["python"])
    s = audio.wait_for(work_dir(), iid, ("recording", "failed"), 6)
    if s and s["state"] == "recording":
        return f"on, microphone: {s['device']}"
    audio.discard(work_dir(), iid)
    return f"off, it did not start: {(s or {}).get('error', 'no answer')}. Go on without it"


def result_file(iid):
    return work_dir() / f"{iid}.pronunciation.json"


def load_pronunciation(iid):
    return read_json(result_file(iid))


def cmd_record(a):
    audio.record(work_dir(), a.id, config()["microphone"], hosts.find_log)


def cmd_analyse(a):
    """Background process: measures, and then deletes the audio. After a first failure the audio waits for one more try."""
    work, model = work_dir(), speech.ready(reports_dir())
    p, over = audio.paths(work, a.id), threading.Event()

    def beat():  # sign of life; stops if the interview is discarded
        while not over.wait(5):
            try:
                os.utime(p["measuring"])
            except OSError:
                return

    threading.Thread(target=beat, daemon=True).start()
    try:
        if model:
            env = {**os.environ, "PYTHONUTF8": "1", "HF_HUB_OFFLINE": "1", "HF_HUB_DISABLE_TELEMETRY": "1"}
            for device, compute in dict.fromkeys([(model["device"], model["compute"]), ("cpu", "int8")]):
                subprocess.run([str(model["python"]), "-B", str(SKILL / "scripts" / "pronounce.py"), str(p["pcm"]),
                                str(work / f"{a.id}.transcript.json"), str(model["folder"]), str(result_file(a.id)), device, compute],
                               env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               creationflags=setup.HIDDEN)
                if load_pronunciation(a.id) or not p["pcm"].exists():
                    break  # without any result the program crashed: try the processor
        r = load_pronunciation(a.id) or {"error": "the speech model did not run" if model else "the speech model is not installed"}
    except OSError as e:
        r = {"error": f"the speech model did not run ({e})"}
    if "error" in r:
        write(result_file(a.id), json.dumps({**r, "attempt": a.attempt}, ensure_ascii=False))
    over.set()
    if "error" not in r or a.attempt > 1:
        audio.remove(work, a.id)  # measured, or no more tries: the voice is no longer needed
    else:
        p["measuring"].unlink(missing_ok=True)  # the recorder's process deletes the audio if nobody tries again
        audio.launch(["_guard", "--id", a.id])


def cmd_guard(a):
    audio.guard(work_dir(), a.id, lambda: None)


def cmd_pronunciation(a):
    pcm = audio.paths(work_dir(), a.id)["pcm"]
    end = time.time() + 100
    while audio.measuring(work_dir(), a.id) and time.time() < end:
        time.sleep(.5)
    r = load_pronunciation(a.id)
    if not r:
        print("Still measuring. Run this command again." if audio.measuring(work_dir(), a.id) else
              "It is not being measured. Run transcript first." if pcm.exists() else "There is no recording for this interview.")
    elif "error" in r:
        print(f"Pronunciation could not be measured: {r['error']}\n" + ("To try once more, run transcript and then this command again."
              if pcm.exists() else "The recording was deleted."))
    else:
        print(f"CLARITY: {r['clarity']}% ({pages.clarity_band(r['clarity'])}), from {r['words']} words. "
              f"Unclear: {r['unclear_per_100']} per 100 words.\nPACE: {r['words_per_minute']} words per minute. "
              f"PAUSES of a second or more inside answers: {r['pauses_per_minute']} per minute.\n\nUNCLEAR WORDS, worst first "
              "(said = call transcript, heard = second listener)")
        for u in r["unclear"]:
            print(f"- said: {u['said']} | heard: {u['heard'] or 'the same, with doubt'} | {u['clarity']}%\n    phrase ({u['turn']}): {u['before']} [{u['said']}] {u['after']}\n    heard: ...{u['context']}...")


def cmd_discard(a):
    gone = audio.discard(work_dir(), a.id)
    meta_file = work_dir() / f"{a.id}.meta.json"
    meta = read_json(meta_file)
    if meta:
        write(meta_file, json.dumps({**meta, "closed": "discarded"}, ensure_ascii=False))
    if not gone:
        sys.exit(f"The recording stopped, but this file is in use and could not be deleted: {audio.paths(work_dir(), a.id)['pcm']}")
    print("Recording stopped and deleted.")


def cmd_cleanup(_):
    print("Cleanup: " + (delete_recordings() or "there was no audio to delete") + ".")


def cmd_mic(a):
    cfg = config()
    if not audio.WINDOWS and importlib.util.find_spec("sounddevice") is None:  # it lives in the speech folder
        python = speech.paths(reports_dir())["python"]
        if not python.exists() or os.environ.get("ETI_RELAUNCHED"):
            sys.exit("The microphone needs the speech model on this system. Run: speech install")
        sys.exit(subprocess.run([str(python), "-B", *sys.argv], env={**os.environ, "ETI_RELAUNCHED": "1"}).returncode)
    try:
        names, default = audio.devices()
        index, name = audio.pick(cfg["microphone"])
        accepted = audio.supported(index)
    except OSError as e:
        sys.exit(f"Microphone problem: {e}")
    print("Microphones:\n" + "\n".join(f"  {n}{'  (system default)' if i == default else ''}" for i, n in enumerate(names)))
    print(f"In use: {name}. Accepts the recording format: {'yes' if accepted else 'no'}")
    if a.test and os.environ.get("ETI_NO_OPEN"):
        print("Automated test: the microphone was not opened.")
    elif a.test:
        print("Speak normally for five seconds...", flush=True)
        peak = 0
        for n, data in enumerate(source := audio.microphone(index)):
            peak = max(peak, max(memoryview(data).cast("h"), default=0))
            if n == 19:
                break
        source.close()
        level = round(100 * peak / 32768)
        print(f"Loudest sound: {level}%. " + ("Good." if level >= 5 else "Too quiet: check the microphone or choose another one.")
              + " Nothing was saved.")


# ---------------------------------------------------------------- transcript

def read_transcript(iid):
    """Numbered turns. The copy saved in .work survives if the session log is deleted later."""
    turns, count = [], Counter()
    for role, text, ts, origin in hosts.read(iid):
        if turns and turns[-1]["id"][0] == role:
            turns[-1]["text"] += " " + text
            turns[-1]["at"] = ts
            turns[-1]["lines"] += 1
        else:
            count[role] += 1
            turns.append({"id": f"{role}{count[role]}", "text": text, "from": ts, "at": ts, "lines": 1})
        turns[-1]["voice"] = turns[-1].get("voice", False) or origin == "voice"
    saved = work_dir() / f"{iid}.transcript.json"
    size = lambda ts: sum(len(t["text"]) for t in ts)
    old = read_json(saved) or []
    if not isinstance(old, list) or any("lines" not in t for t in old if isinstance(t, dict)):
        # written by the agent, not by this script: use it only when the host kept no conversation
        if any(t["id"][0] == "C" for t in turns):
            old = []
        else:
            try:
                return hosts.parse_turns(saved.read_text(encoding="utf-8-sig"))
            except ValueError as e:
                sys.exit(f"The transcript in {saved} cannot be read: {e}")
    if size(old) > size(turns):
        return old
    if turns:
        write(saved, json.dumps(turns, ensure_ascii=False, indent=1))
    return turns


def coverage(turns):
    c = [t for t in turns if t["id"][0] == "C"]
    i = [t for t in turns if t["id"][0] == "I"]
    return {"source": "voice" if any(t.get("voice") for t in turns) else "messages",
            "candidate_lines": sum(t.get("lines", 1) for t in c), "candidate_words": sum(len(words(t["text"])) for t in c),
            "interviewer_lines": sum(t.get("lines", 1) for t in i), "interviewer_words": sum(len(words(t["text"])) for t in i)}


def cmd_transcript(a):
    recorded = audio.stop(work_dir(), a.id)
    if a.source:
        try:
            given = hosts.parse_turns(Path(a.source).read_text(encoding="utf-8-sig"))
        except OSError as e:
            sys.exit(f"Cannot read {a.source}: {e.strerror or e}")
        except ValueError as e:
            sys.exit(f"Cannot use {a.source}: {e}")
        write(work_dir() / f"{a.id}.transcript.json", json.dumps(given, ensure_ascii=False, indent=1))
    turns = read_transcript(a.id)
    if not turns:
        sys.exit("No recorded conversation found for this id. Check the id. If it is right, this program keeps no log that can be "
                 "read: write the whole conversation, word for word and with every mistake, to a text file, one turn on each line, "
                 "\"I: ...\" for the interviewer and \"C: ...\" for the candidate, and run transcript --id " + a.id + " --from FILE")
    if a.source and not turns[0].get("rebuilt"):
        print("note: the recorded conversation was found, so it is used in place of the file")
    if audio.paths(work_dir(), a.id)["pcm"].exists() and recorded and recorded["state"] == "stopped":
        old = load_pronunciation(a.id)
        if (not old or "error" in old) and not audio.measuring(work_dir(), a.id):
            result_file(a.id).unlink(missing_ok=True)
            audio.paths(work_dir(), a.id)["measuring"].touch()
            audio.launch(["_analyse", "--id", a.id, "--attempt", str((old or {}).get("attempt", 0) + 1)])
        print(f"PRONUNCIATION: {round(recorded['seconds'] / 60)} min recorded ({recorded['why']}), being measured now")
    v = coverage(turns)
    print("SOURCE: " + ("rebuilt by the agent, there is no recorded log" if turns[0].get("rebuilt") else
          "voice call, every spoken line" if v["source"] == "voice" else "typed or dictated messages"))
    print(f"CANDIDATE: {v['candidate_lines']} lines, {v['candidate_words']} words. "
          f"INTERVIEWER: {v['interviewer_lines']} lines, {v['interviewer_words']} words.")
    print("I = interviewer, C = candidate\n")
    for t in turns:
        print(f"{t['id']}: {t['text']}\n")


# ---------------------------------------------------------------- build

def words(text):
    return re.findall(r"[A-Za-zÀ-ÿ]+(?:['’][A-Za-z]+)?|\d+", text)


def quote_regex(said):
    toks = re.findall(r"\w+", pages.plain(said))
    return re.compile(r"\b" + r"\W+".join(map(re.escape, toks)) + r"\b", re.I) if toks else None


def check(d, turns, measured=None, areas=None):
    err = []

    def need(obj, keys, where):
        for k in keys:
            if not isinstance(obj, dict) or k not in obj:
                err.append(f"{where}: missing \"{k}\"")
                return False
        return True

    def score(v, where, null_ok=True):
        if v is None and null_ok:
            return
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 10:
            err.append(f"{where}: score must be a number from 0 to 10{' or null' if null_ok else ''}")

    def both(v, where):
        """Text shown in both languages: {"en": "...", "pt": "..."}."""
        if isinstance(v, list):
            for n, x in enumerate(v, 1):
                both(x, f"{where}[{n}]")
        elif not (isinstance(v, dict) and all(isinstance(v.get(k), str) and v[k].strip() for k in ("en", "pt"))):
            err.append(f"{where}: needs text in both languages, {{\"en\": \"...\", \"pt\": \"...\"}}")

    if not need(d, ["title", "summary", "areas", "mode", "english", "technical"], "root"):
        return err
    en, te = d["english"], d["technical"]
    both(d["title"], "title")
    both(d["summary"], "summary")
    if not isinstance(d["areas"], list) or not 1 <= len(d["areas"]) <= 3:
        err.append("areas: a list with one to three names")
    elif areas:
        for x in d["areas"]:
            if x not in areas:
                err.append(f"areas: \"{x}\" is not valid, use one of: {'; '.join(areas)}")
    if need(en, ["aspects", "level_rationale", "next_level", "strengths", "corrections", "vocabulary", "practice"],
            "english") and need(en["aspects"], ASPECTS, "english.aspects"):
        for k in ASPECTS:
            if need(en["aspects"][k], ["level", "comment"], f"aspects.{k}") and en["aspects"][k]["level"] not in LEVELS:
                err.append(f"aspects.{k}: level must be one of {' '.join(LEVELS)}")
            both(en["aspects"][k].get("comment"), f"aspects.{k}.comment")
        for k in ("level_rationale", "next_level", "strengths"):
            both(en[k], f"english.{k}")
        said_by = {t["id"]: t["text"] for t in turns if t["id"][0] == "C"}
        for i, c in enumerate(en["corrections"], 1):
            w = f"corrections[{i}]"
            if not need(c, ["turn", "said", "correct", "kind", "pattern", "why"], w):
                continue
            both(c["why"], f"{w}.why")
            if c["kind"] not in KINDS:
                err.append(f"{w}: kind must be one of {KINDS}")
            if c["pattern"] not in PATTERNS:
                err.append(f"{w}: pattern must be one of {PATTERNS}")
            if pages.plain(c["said"]).split() == pages.plain(c["correct"]).split():
                err.append(f"{w}: \"said\" and \"correct\" are the same")
            rx = quote_regex(c["said"])
            if not rx or not rx.search(said_by.get(c["turn"], "")):
                found = [t for t, x in said_by.items() if rx and rx.search(x)]
                hint = f"it is in {found[0]}" if found else "copy the exact words from one candidate turn"
                err.append(f"{w}: this quote is not in {c['turn']} ({hint}): {c['said']}")
        for i, v in enumerate(en["vocabulary"], 1):
            if need(v, ["term", "meaning", "example"], f"vocabulary[{i}]"):
                both(v["meaning"], f"vocabulary[{i}].meaning")
        for i, v in enumerate(en["practice"], 1):
            if need(v, ["title", "how"], f"practice[{i}]"):
                both([v["title"], v["how"]], f"practice[{i}]")
        pr = en.get("pronunciation")
        if measured and not pr:
            err.append("english: missing \"pronunciation\", because this interview was measured (see the pronunciation command)")
        elif pr and not measured:
            err.append("english.pronunciation: remove it, this interview has no measurement")
        elif pr and need(pr, ["comment", "words"], "english.pronunciation"):
            both(pr["comment"], "pronunciation.comment")
            known = {u["said"] for u in measured["unclear"]}
            for i, v in enumerate(pr["words"], 1):
                if need(v, ["said", "sound", "tip"], f"pronunciation.words[{i}]"):
                    both(v["tip"], f"pronunciation.words[{i}].tip")
                    if v["said"] not in known:
                        err.append(f"pronunciation.words[{i}]: \"{v['said']}\" is not in the list of unclear words")
    if need(te, ["summary", "dimensions", "questions", "strengths", "study"], "technical"):
        both(te["summary"], "technical.summary")
        both(te["strengths"], "technical.strengths")
        if need(te["dimensions"], DIMENSIONS, "technical.dimensions"):
            for k in DIMENSIONS:
                score(te["dimensions"][k], f"dimensions.{k}")
        for i, q in enumerate(te["questions"], 1):
            w = f"questions[{i}]"
            if need(q, ["kind", "question", "answer", "score", "good", "wrong", "missing", "better_answer"], w):
                score(q["score"], w)
                for k in ("question", "answer", "good", "wrong", "missing"):
                    both(q[k], f"{w}.{k}")
                if q["kind"] not in Q_KINDS:
                    err.append(f"{w}: kind must be one of {Q_KINDS}")
        for i, v in enumerate(te["study"], 1):
            if need(v, ["topic", "why"], f"study[{i}]"):
                both([v["topic"], v["why"]], f"study[{i}]")
    return err


def compute(d, turns):
    en, te = d["english"], d["technical"]
    vals = [LEVELS[en["aspects"][k]["level"]] for k in ASPECTS]
    # mean of the five aspects, never more than one full level above the weakest one
    mean = min(sum(vals) / 5, min(vals) + 1)
    level = max((l for l in LEVELS if LEVELS[l] <= mean + 0.2), key=LEVELS.get, default="A1")

    texts = [t["text"] for t in turns if t["id"][0] == "C"]
    ws = [w.lower() for t in texts for w in words(t)]
    counted = [c for c in en["corrections"] if not c.get("maybe_stt")]
    errors = [c for c in counted if c["kind"] != "natural"]
    n = max(len(ws), 1)
    # only the voice call keeps the hesitations in the text
    fillers = len(re.findall(r"\b(?:u+h+m*|u+m+|e+r+m*|you know|i mean|stuff like that)\b", " ".join(texts), re.I))
    spoken = any(t.get("voice") for t in turns)

    dims = [v for v in te["dimensions"].values() if v is not None]
    qs = [q["score"] for q in te["questions"] if q["score"] is not None]
    parts = [sum(x) / len(x) for x in (dims, qs) if x]
    times = [datetime.fromisoformat(t["at"].replace("Z", "+00:00")) for t in turns if t.get("at")]
    minutes = round((max(times) - datetime.fromisoformat(d["started_at"])).total_seconds() / 60) if times else None
    return {
        "level": level, "level_value": round(mean, 2), "provisional": len(ws) < MIN_WORDS,
        "words": len(ws), "unique_words": len(set(ws)), "answers": len(texts),
        "words_per_answer": round(len(ws) / max(len(texts), 1)), "errors": len(errors),
        "errors_per_100": round(100 * len(errors) / n, 1),
        "fillers_per_100": round(100 * fillers / n, 1) if spoken else None,
        "tech_score": round(sum(parts) / len(parts), 1) if parts else None,
        "minutes": max(minutes, 1) if minutes is not None else None,
    }


def cmd_build(a):
    src = Path(a.json) if a.json else work_dir() / f"{a.id}.json"
    try:
        d = json.loads(src.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"Write the assessment JSON first: {src}")
    except ValueError as e:
        sys.exit(f"Invalid JSON in {src}: {e}")

    turns = read_transcript(a.id)
    recorded = bool(turns) and not any(t.get("rebuilt") for t in turns)
    turns = turns or d.get("transcript") or []
    if not any(t["id"][0] == "C" for t in turns):
        sys.exit("There is nothing said by the candidate in the transcript, so there is nothing to assess.")
    measured = load_pronunciation(a.id)
    if measured and "error" in measured:
        measured = None
    cfg = config()
    meta = read_json(work_dir() / f"{a.id}.meta.json")
    focus = [*cfg["topics"], *((meta or {}).get("focus") or {}).get("topics", [])]
    areas = list(dict.fromkeys([*all_areas(), *(t for t in focus if t != "default")]))
    problems = check(d, turns, measured, areas)
    if problems:
        sys.exit("Fix these problems in the JSON and run build again:\n- " + "\n- ".join(problems))

    if meta:
        if d["mode"] != "random":
            meta.pop("scenario", None)
        for k in ("area", "closed"):
            meta.pop(k, None)
        d.update(meta)
    else:
        start = datetime.strptime(a.id, "eti-%Y%m%d-%H%M%S").astimezone()
        d.update(id=a.id, started_at=start.isoformat(timespec="seconds"))
    d["transcript"], d["transcript_recorded"] = turns, recorded
    d["coverage"] = coverage(turns)
    d["computed"] = compute(d, turns)
    d["pronunciation"] = measured

    folder = pages_dir()
    same = [h["file"] for h in load_history() if h.get("id") == a.id]
    if same:
        out = reports_dir() / same[0]
    else:
        start = datetime.fromisoformat(d["started_at"])
        out = folder / (PREFIX + start.strftime("%Y-%m-%d-%H-%M") + ".html")
        if out.exists():
            out = folder / (PREFIX + start.strftime("%Y-%m-%d-%H-%M-%S") + ".html")
    write(out, pages.report(d, setup.profile(cfg)))
    index = rebuild_index()

    c, v = d["computed"], d["coverage"]
    print(f"Transcript: {v['candidate_words']} words from you and {v['interviewer_words']} from the interviewer, source: {v['source']}")
    note = " (provisional, very little speech)" if c["provisional"] else ""
    print(f"English level: {c['level']}{note}\nHiring view: {pages.market(c['level'])[1]}"
          f"\nMistakes: {c['errors']} ({c['errors_per_100']} per 100 words)\nTechnical score: {c['tech_score']}/10"
          f"\nReport: {out}\nHistory: {index}")
    if measured:
        print(f"Clarity of speech: {measured['clarity']}% ({pages.clarity_band(measured['clarity'])})")
    if audio.paths(work_dir(), a.id)["pcm"].exists() and not measured and not audio.measuring(work_dir(), a.id):
        audio.discard(work_dir(), a.id)
        print("Note: the recording was not measured, and it was deleted.")
    if not recorded:
        print("Note: no recorded log was found, so the report says the transcript was rebuilt from the conversation.")
    if a.open:
        show(out)


def outdated():
    """The skill was updated after the pages were made."""
    try:
        with open(reports_dir() / "index.html", encoding="utf-8") as f:
            return pages.STAMP not in f.read(1000)
    except FileNotFoundError:
        return False


def rebuild_index():
    if outdated():
        rebuild_reports()
    out = reports_dir() / "index.html"
    write(out, pages.index(load_history(), setup.profile(config())))
    return out


def rebuild_reports():
    """Writes every report again from the data inside it. Returns (rebuilt, failed)."""
    done = failed = 0
    for d in load_history():
        name = d.pop("file")
        try:
            write(reports_dir() / name, pages.report(d, setup.profile(config())))
            done += 1
        except Exception as e:
            failed += 1
            print(f"warning: {name} was not rebuilt ({type(e).__name__}: {e})", file=sys.stderr)
    return done, failed


def rebuild_all():
    result = rebuild_reports()
    write(reports_dir() / "index.html", pages.index(load_history(), setup.profile(config())))
    return result


def cmd_index(a):
    out = rebuild_index()
    print(f"History: {out}")
    if a.open:
        show(out)


def cmd_config(a):
    cfg = config()
    if a.microphone is not None:
        cfg["microphone"] = a.microphone.strip()
        setup.save(cfg)
    preferences(cfg)
    print(f"file: {setup.config_file()}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    s = sub.add_parser("setup", help="only what is given changes")
    s.add_argument("--name")
    s.add_argument("--topics", help='"A; B", or default for everything')
    s.add_argument("--technologies", help='"X; Y"')
    s.add_argument("--job")
    s.add_argument("--folder", help="full path, for the reports and the speech model")
    s.add_argument("--pronunciation", choices=["on", "off"])
    s.add_argument("--microphone", help="part of the name, or empty for the system default")
    s.set_defaults(fn=cmd_setup)
    s = sub.add_parser("speech")
    s.add_argument("action", choices=["check", "install", "status", "remove"])
    s.add_argument("--model", help=", ".join(speech.MODELS))
    s.add_argument("--cpu", action="store_true", help="do not use the graphics card")
    s.add_argument("--wait", type=float, default=0, metavar="SECONDS")
    s.set_defaults(fn=cmd_speech)
    s = sub.add_parser("_install")  # the ones that start with _ run in the background
    s.add_argument("--model")
    s.add_argument("--run")
    s.add_argument("--cpu", action="store_true")
    s.set_defaults(fn=cmd_install)
    sub.add_parser("start").set_defaults(fn=cmd_start)
    sub.add_parser("cleanup").set_defaults(fn=cmd_cleanup)
    s = sub.add_parser("transcript")
    s.add_argument("--id", required=True)
    s.add_argument("--from", dest="source", metavar="FILE", help="conversation written by the agent, when the host keeps no log")
    s.set_defaults(fn=cmd_transcript)
    for name, fn in (("pronunciation", cmd_pronunciation), ("discard", cmd_discard),
                     ("_record", cmd_record), ("_analyse", cmd_analyse), ("_guard", cmd_guard)):
        s = sub.add_parser(name)
        s.add_argument("--id", required=True)
        s.add_argument("--attempt", type=int, default=1, help=argparse.SUPPRESS)
        s.set_defaults(fn=fn)
    s = sub.add_parser("mic")
    s.add_argument("--test", action="store_true")
    s.set_defaults(fn=cmd_mic)
    s = sub.add_parser("build")
    s.add_argument("--id", required=True)
    s.add_argument("--json")
    s.add_argument("--open", action="store_true")
    s.set_defaults(fn=cmd_build)
    s = sub.add_parser("index")
    s.add_argument("--open", action="store_true")
    s.set_defaults(fn=cmd_index)
    s = sub.add_parser("config")
    s.add_argument("--microphone", help="part of the name, or empty for the system default")
    s.set_defaults(fn=cmd_config)
    a = p.parse_args()
    if getattr(a, "id", None) and not re.match(r"eti-\d{8}-\d{6}$", a.id):
        sys.exit(f"This is not an interview id: {a.id}")
    a.fn(a)


if __name__ == "__main__":
    main()
