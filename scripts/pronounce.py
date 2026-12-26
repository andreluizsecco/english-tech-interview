"""Measures how clearly the candidate spoke, with a Whisper model on this computer. Runs offline.

usage: pronounce.py <audio.pcm> <transcript.json> <model folder> <result.json> <device> <compute type>
       pronounce.py --check <model folder> <device> <compute type>
Runs with the Python of the speech folder, which has faster-whisper (see speech.py).
"""
import ctypes
import difflib
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
UNCLEAR = .6
PAUSE = 1.0
LISTENING = 5.0  # a longer gap is the other person talking, not a pause


NUMBERS = {w: str(n) for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
           "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
NUMBERS.update({w: str(n * 10) for n, w in enumerate("thirty forty fifty sixty seventy eighty ninety".split(), 3)})


def tokens(text):
    """Words in lower case, with "three" and "3" written the same way."""
    return [NUMBERS.get(t, t) for t in re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower().replace("’", "'"))]


def matched(a, b):
    """Positions of a that also appear, in order, in b."""
    out = set()
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        if m.size > 1 or (m.size == 1 and len(a[m.a]) > 3):
            out.update(range(m.a, m.a + m.size))
    return out


def measure(segments, turns):
    """segments: lists of (word, probability, start, end)."""
    side = {r: [t for x in turns if x["id"][0] == r for t in tokens(x["text"])] for r in "CI"}
    flat = [(n, i, t) for n, s in enumerate(segments) for i, w in enumerate(s) for t in tokens(w[0])]
    said = [t for _, _, t in flat]
    hit = {r: matched(said, side[r]) for r in "CI"}
    mine, other = [], 0
    for n, s in enumerate(segments):
        idx = [k for k, f in enumerate(flat) if f[0] == n]
        c, i = (sum(k in hit[r] for k in idx) for r in "CI")
        # without headphones the microphone also hears the interviewer: keep only what the candidate said
        if idx and c > i and c >= .3 * len(idx):
            mine.append(s)
        else:
            other += len(idx)
    ws = [w for s in mine for w in s if tokens(w[0])]
    if not ws:
        return {"error": "none of the recorded speech matches the candidate's answers"}

    heard = [(k, t) for k, w in enumerate(ws) for t in tokens(w[0])]
    a, b = side["C"], [t for _, t in heard]
    # every word the candidate said, as written in the call transcript, to show the whole phrase
    raw = [(x["id"], w) for x in turns if x["id"][0] == "C" for w in x["text"].split()]
    at = [n for n, (_, w) in enumerate(raw) for _ in tokens(w)]
    unclear, used, same = [], set(), {}

    def phrase(i1, i2):
        """Said words, plus the text around them inside the same sentence."""
        lo, hi = at[i1], at[i2 - 1] + 1
        turn, s, f = raw[lo][0], lo, hi
        while s > 0 and lo - s < 10 and raw[s - 1][0] == turn and raw[s - 1][1][-1] not in ".?!":
            s -= 1
        while f < len(raw) and f - hi < 10 and raw[f][0] == turn and raw[f - 1][1][-1] not in ".?!":
            f += 1
        join = lambda p, q: " ".join(w for _, w in raw[p:q])
        return {"said": join(lo, hi).strip(".,;:?!"), "turn": turn, "before": join(s, lo), "after": join(hi, f)}

    text = lambda lo, hi: " ".join(w[0].strip() for w in ws[max(0, lo):hi])
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            same.update((heard[j1 + n][0], i1 + n) for n in range(i2 - i1))
        if op == "replace" and i2 - i1 <= 3 and j2 - j1 <= 3 and any(len(x) > 2 for x in a[i1:i2]):
            ks = [heard[j][0] for j in range(j1, j2)]
            used.update(ks)
            unclear.append({**phrase(i1, i2), "heard": " ".join(b[j1:j2]),
                            "clarity": round(100 * min(ws[k][1] for k in ks)), "context": text(ks[0] - 5, ks[-1] + 6)})
    for k, w in enumerate(ws):
        if w[1] < UNCLEAR and k not in used and k in same and len(tokens(w[0])[0]) > 2:
            unclear.append({**phrase(same[k], same[k] + 1), "heard": None, "clarity": round(100 * w[1]), "context": text(k - 5, k + 6)})
    unclear.sort(key=lambda u: u["clarity"])

    gaps = [b[2] - a[3] for s in mine for a, b in zip(s, s[1:])]
    # Whisper can stretch one word, or one segment, over a long silence: count only real speaking time
    talk = sum(min(w[3] - w[2], 1.5) for s in mine for w in s) + sum(g for g in gaps if 0 < g < LISTENING)
    minutes = max(talk, 1) / 60
    return {
        "clarity": round(100 * sum(w[1] for w in ws) / len(ws), 1), "words": len(ws),
        "unclear_per_100": round(100 * sum(w[1] < UNCLEAR for w in ws) / len(ws), 1),
        "words_per_minute": round(len(ws) / minutes), "pauses_per_minute": round(sum(PAUSE <= g < LISTENING for g in gaps) / minutes, 1),
        "seconds": round(talk), "left_out": other, "unclear": unclear[:40],
    }


def gpu_libraries():
    """Lets ctranslate2 find the NVIDIA libraries that pip installed."""
    folders = [p for base in map(Path, sys.path) for p in (base / "nvidia").glob("*/bin" if os.name == "nt" else "*/lib")]
    if os.name == "nt":
        os.environ["PATH"] = os.pathsep.join([*map(str, folders), os.environ.get("PATH", "")])
        for p in folders:
            os.add_dll_directory(str(p))
        return
    left = [f for p in folders for f in sorted(p.glob("lib*.so*"))]
    for _ in range(4):  # they need each other: try again until all are loaded
        waiting = []
        for f in left:
            try:
                ctypes.CDLL(str(f), mode=ctypes.RTLD_GLOBAL)
            except OSError:
                waiting.append(f)
        left = waiting


def load(folder, device, compute):
    if device == "cuda":
        gpu_libraries()
    from faster_whisper import WhisperModel
    return WhisperModel(folder, device=device, compute_type=compute, local_files_only=True)


def listen(model, sound, **more):
    # no hints and no memory of earlier text: we want what it hears, not what it would guess
    segs, _ = model.transcribe(sound, language="en", word_timestamps=True, temperature=0,
                               condition_on_previous_text=False, **more)
    return [[(w.word, w.probability, w.start, w.end) for w in s.words] for s in segs if s.words]


def main(pcm, transcript, folder, out, device, compute):
    began = time.time()
    try:
        sound = np.fromfile(pcm, np.int16).astype(np.float32) / 32768
        if len(sound) < 16000 or np.abs(sound).max() < .005:
            raise ValueError("the recording is silent, so the wrong microphone may be selected")
        try:
            segments = listen(load(folder, device, compute), sound, vad_filter=True)
        except Exception:
            if device == "cpu":
                raise
            device = "cpu"  # the graphics card may be busy or out of memory
            segments = listen(load(folder, "cpu", "int8"), sound, vad_filter=True)
        result = measure(segments, json.loads(Path(transcript).read_text(encoding="utf-8")))
        result.update(model=Path(folder).name, device=device)
    except Exception as e:
        result = {"error": str(e) if isinstance(e, ValueError) else f"{type(e).__name__}: {e}"}
    result["took"] = round(time.time() - began)
    tmp = Path(out + ".tmp")
    tmp.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(out)


def check(folder, device, compute):
    """Loads the model and really uses it: some GPU problems only appear then."""
    noise = np.random.default_rng(1).normal(0, .01, 16000 * 5).astype(np.float32)
    listen(load(folder, device, compute), noise)
    print("model works")


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        check(*sys.argv[2:5])
    else:
        main(*sys.argv[1:7])
