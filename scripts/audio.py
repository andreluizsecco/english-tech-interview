"""Microphone recording for the interview. Nothing leaves the computer.

The recording is raw audio (16 kHz, mono, 16 bits) in the .work folder, deleted after it is measured.
Windows: standard library only. macOS and Linux: runs with the Python of the speech folder, which has sounddevice.

Files of one interview, all deleted together: <id>.pcm (the voice), .stop (asks the recorder to stop),
.recording.json (its state) and .measuring (touched all the time while the voice is being measured).
"""
import ctypes as C
import json
import os
import signal
import subprocess
import sys
import threading
import time
import wave
from ctypes import wintypes as W
from pathlib import Path

from setup import read_json, write

RATE = 16000
WINDOWS = sys.platform == "win32"
CHUNK = RATE * 2 // 4  # a quarter of a second
MAX_SECONDS = 2 * 3600
IDLE_SECONDS = float(os.environ.get("ETI_IDLE_SECONDS") or 600)  # nothing new in the conversation: the interview was abandoned
KEEP_SECONDS = float(os.environ.get("ETI_KEEP_SECONDS") or 1800)  # after recording, the longest that audio waits for the report
ALIVE = 60  # a background process that wrote nothing for this long is dead
VOICE = 600  # a sound above this (of 32768) is a sign of life when there is no session log


class Format(C.Structure):
    _pack_ = 1
    _fields_ = [("tag", W.WORD), ("channels", W.WORD), ("rate", W.DWORD), ("bytes", W.DWORD),
                ("align", W.WORD), ("bits", W.WORD), ("extra", W.WORD)]


class Header(C.Structure):
    _fields_ = [("data", C.c_void_p), ("size", W.DWORD), ("used", W.DWORD), ("user", C.c_void_p),
                ("flags", W.DWORD), ("loops", W.DWORD), ("next", C.c_void_p), ("reserved", C.c_void_p)]


class Caps(C.Structure):
    _fields_ = [("mid", W.WORD), ("pid", W.WORD), ("version", W.UINT), ("name", C.c_wchar * 32),
                ("formats", W.DWORD), ("channels", W.WORD), ("reserved", W.WORD)]


def winmm():
    m = C.WinDLL("winmm")
    m.waveInOpen.argtypes = [C.c_void_p, W.UINT, C.c_void_p, C.c_void_p, C.c_void_p, W.DWORD]
    for f in ("waveInPrepareHeader", "waveInAddBuffer", "waveInUnprepareHeader"):
        getattr(m, f).argtypes = [C.c_void_p, C.c_void_p, W.UINT]
    for f in ("waveInStart", "waveInReset", "waveInClose"):
        getattr(m, f).argtypes = [C.c_void_p]
    m.waveInGetDevCapsW.argtypes = [C.c_void_p, C.c_void_p, W.UINT]
    m.waveInMessage.argtypes = [C.c_void_p, W.UINT, C.c_void_p, C.c_void_p]
    return m


def sound():
    """The sounddevice library, for macOS and Linux."""
    try:
        import sounddevice
        return sounddevice
    except ImportError:
        raise OSError("the recorder is not installed; run: speech install")
    except OSError:
        raise OSError("the PortAudio library is missing; on Debian or Ubuntu run: sudo apt install libportaudio2")


def devices():
    """(list of names, index of the system default). Windows cuts the names at 31 characters."""
    if not WINDOWS:
        sd = sound()
        found = [d for d in sd.query_devices() if d["max_input_channels"] > 0]
        try:
            default = sd.query_devices(kind="input")["index"]
        except (ValueError, sd.PortAudioError):
            default = -1
        return [d["name"] for d in found], next((n for n, d in enumerate(found) if d["index"] == default), 0)
    m, names = winmm(), []
    for i in range(m.waveInGetNumDevs()):
        c = Caps()
        names.append(c.name if m.waveInGetDevCapsW(i, C.byref(c), C.sizeof(c)) == 0 else "?")
    default, flags = W.DWORD(0), W.DWORD(0)
    m.waveInMessage(C.c_void_p(0xFFFFFFFF), 0x2015, C.byref(default), C.byref(flags))
    return names, default.value


def pick(wanted):
    names, default = devices()
    if not names:
        raise OSError("no microphone found")
    if wanted:
        for i, n in enumerate(names):
            if wanted.lower()[:31] in n.lower():
                return i, n
        raise OSError(f"microphone not found: {wanted}")
    return (default, names[default]) if default < len(names) else (0, names[0])


def audio_format():
    return Format(1, 1, RATE, RATE * 2, 2, 16, 0)


def inputs(sd):
    """Position in our list of microphones -> number of the device in sounddevice."""
    return [d["index"] for d in sd.query_devices() if d["max_input_channels"] > 0]


def supported(index):
    """Asks the system if the device accepts our format. Does not open the microphone."""
    if not WINDOWS:
        sd = sound()
        try:
            sd.check_input_settings(device=inputs(sd)[index], channels=1, dtype="int16", samplerate=RATE)
            return True
        except (ValueError, sd.PortAudioError):
            return False
    f = audio_format()
    return winmm().waveInOpen(None, index, C.byref(f), None, None, 1) == 0


def microphone(index):
    """Yields audio pieces until the caller stops."""
    if not WINDOWS:
        sd = sound()
        try:
            with sd.RawInputStream(device=inputs(sd)[index], channels=1, dtype="int16", samplerate=RATE,
                                   blocksize=CHUNK // 2) as stream:
                while True:
                    yield bytes(stream.read(CHUNK // 2)[0])
        except sd.PortAudioError as e:
            raise OSError(f"the system refused the microphone ({e})")
    m, h, f = winmm(), C.c_void_p(), audio_format()
    code = m.waveInOpen(C.byref(h), index, C.byref(f), None, None, 0)
    if code:
        raise OSError(f"Windows refused to open the microphone (code {code})")
    size, ring = C.sizeof(Header), []
    try:
        for _ in range(16):  # four seconds of slack
            buf = C.create_string_buffer(CHUNK)
            hdr = Header(C.cast(buf, C.c_void_p), CHUNK, 0, None, 0, 0, None, None)
            m.waveInPrepareHeader(h, C.byref(hdr), size)
            m.waveInAddBuffer(h, C.byref(hdr), size)
            ring.append((buf, hdr))
        code = m.waveInStart(h)
        if code:
            raise OSError(f"Windows refused to start recording (code {code})")
        n = 0
        while True:
            buf, hdr = ring[n % len(ring)]
            waited = 0
            while not hdr.flags & 1:  # filled by Windows
                time.sleep(.05)
                waited += .05
                if waited > 5:
                    raise OSError("the microphone stopped sending audio")
            data = buf.raw[:hdr.used]
            m.waveInAddBuffer(h, C.byref(hdr), size)
            n += 1
            yield data
    finally:
        m.waveInReset(h)
        for _, hdr in ring:
            m.waveInUnprepareHeader(h, C.byref(hdr), size)
        m.waveInClose(h)


def from_file(path):
    """Used by the tests in place of the microphone."""
    with wave.open(path) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, 1, 2)
        while data := w.readframes(CHUNK // 2):
            yield data
    while True:
        time.sleep(.1)
        yield b""


def paths(work, iid):
    return {k: Path(work) / f"{iid}.{k}" for k in ("pcm", "stop", "recording.json", "measuring")}


def record(work, iid, wanted, find_log):
    """Background process: records, then stays as the guard of the audio until it is deleted."""
    p = paths(work, iid)
    state = {"state": "starting", "started": time.time(), "pid": os.getpid()}

    def save(**new):
        state.update(new, at=time.time())
        write(p["recording.json"], json.dumps(state, ensure_ascii=False))

    seconds, peak, why, error, source = 0.0, 0, None, None, None
    save()
    try:
        fake = os.environ.get("ETI_AUDIO_SOURCE")
        index, name = (None, "test file") if fake else pick(wanted)
        source = from_file(fake) if fake else microphone(index)
        log, alive, size, beat, looks = None, time.time(), 0, time.time(), 0
        found, search = [], None
        with p["pcm"].open("wb") as out:
            for data in source:
                out.write(data)
                seconds += len(data) / 2 / RATE
                loud = max(memoryview(data).cast("h"), default=0)
                peak, now = max(peak, loud), time.time()
                if state["state"] == "starting":
                    save(state="recording", device=name)
                if loud > VOICE and not log:
                    alive = now
                if now - beat > min(10, IDLE_SECONDS / 4):
                    beat, looks = now, looks + 1
                    out.flush()
                    save()
                    if not log and not (search and search.is_alive()) and (looks < 12 or looks % 6 == 0):
                        # apart from the recording, because reading big logs takes time
                        search = threading.Thread(target=lambda: found.append(find_log(iid)), daemon=True)
                        search.start()
                    log = log or next(filter(None, found), None)
                    try:
                        grown = log.stat().st_size if log else 0
                    except OSError:
                        log, grown = None, 0
                        found.clear()
                    if grown != size:
                        size, alive = grown, now
                why = ("finished" if p["stop"].exists() else "too long" if seconds > MAX_SECONDS
                       else "no conversation for ten minutes" if now - alive > IDLE_SECONDS else None)
                if why:
                    break
    except Exception as e:
        error = str(e) or type(e).__name__
    finally:
        if source:
            source.close()
    if error and seconds < 5:
        p["pcm"].unlink(missing_ok=True)
        return save(state="failed", error=error)
    save(state="stopped", why=why or f"the microphone stopped: {error}", seconds=round(seconds, 1), peak=peak)
    guard(work, iid, save)


def guard(work, iid, save):
    """Waits for the report to be made, and deletes the audio if that does not happen in time."""
    p, end, beat = paths(work, iid), time.time() + KEEP_SECONDS, time.time()
    while p["pcm"].exists() and (time.time() < end or measuring(work, iid)):
        if time.time() - beat > 10:
            beat = time.time()
            save()
        time.sleep(.5)
    remove(work, iid)


def launch(args, python=None):
    """Runs one of our own commands in the background, without a window."""
    cmd = [str(python or sys.executable), "-B", str(Path(__file__).with_name("interview.py")), *args]
    quiet = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
    if not WINDOWS:
        subprocess.Popen(cmd, start_new_session=True, **quiet)
        return
    base = 0x08000000 | 0x00000200  # no window, own group
    try:
        subprocess.Popen(cmd, creationflags=base | 0x01000000, **quiet)
    except OSError:
        subprocess.Popen(cmd, creationflags=base, **quiet)


def status(work, iid):
    return read_json(paths(work, iid)["recording.json"])


def active(s):
    return bool(s) and s["state"] in ("starting", "recording") and time.time() - s.get("at", 0) < ALIVE


def measuring(work, iid):
    try:
        return time.time() - paths(work, iid)["measuring"].stat().st_mtime < ALIVE
    except OSError:
        return False


def wait_for(work, iid, states, seconds):
    end = time.time() + seconds
    while time.time() < end:
        s = status(work, iid)
        if s and s["state"] in states:
            return s
        time.sleep(.1)
    return status(work, iid)


def stop(work, iid):
    s = status(work, iid)
    if active(s):
        paths(work, iid)["stop"].touch()
        s = wait_for(work, iid, ("stopped", "failed"), 8)
        if active(s):  # it does not answer: end the process, and keep what it recorded
            try:
                os.kill(s["pid"], signal.SIGTERM)
            except OSError:
                pass
            s = None
    if s and s["state"] == "recording":
        s = None  # the recorder died (computer turned off, for example)
    if not s and paths(work, iid)["pcm"].exists():
        size = paths(work, iid)["pcm"].stat().st_size
        s = {"state": "stopped", "why": "the recorder was interrupted", "seconds": round(size / 2 / RATE, 1)}
    return s


def remove(work, iid):
    """Deletes all the files of a recording. True when the voice is really gone."""
    gone = True
    for f in paths(work, iid).values():
        for n in range(30):
            try:
                f.unlink(missing_ok=True)
                break
            except OSError:  # Windows: still open for a moment
                time.sleep(.1)
        else:
            gone = False
    return gone


def discard(work, iid):
    stop(work, iid)
    return remove(work, iid)


def recordings(work):
    """Ids with a recording or with something left by one."""
    return sorted({f.name[:-len(end)] for end in (".pcm", ".recording.json", ".stop", ".measuring")
                   for f in Path(work).glob("eti-*" + end)})


def sweep(work):
    """Deletes audio whose guard died, for example when the computer was turned off."""
    for iid in recordings(work):
        pcm, s = paths(work, iid)["pcm"], status(work, iid) or {}
        if pcm.exists() and not measuring(work, iid) and time.time() - max(s.get("at", 0), pcm.stat().st_mtime) > KEEP_SECONDS:
            remove(work, iid)
