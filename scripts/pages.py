"""HTML for the interview report and the history page, in English, Portuguese and Spanish. Offline, no external files."""
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from html import escape
from pathlib import Path
from urllib.parse import quote

from texts import DAYS, HELP, LANGS, MONTHS, TEXTS

BASE = ["A1", "A2", "B1", "B2", "C1", "C2"]
LEVELS = {"A1": 1, "A2": 2, "A2+": 2.5, "B1": 3, "B1+": 3.5, "B2": 4, "B2+": 4.5, "C1": 5, "C2": 6}
ASPECTS = {"range": "Range", "accuracy": "Accuracy", "fluency": "Fluency", "interaction": "Interaction", "coherence": "Coherence"}
DIMS = {"requirements": "Requirements", "design": "Design", "tradeoffs": "Trade-offs", "depth": "Depth",
        "scale_reliability": "Scale and reliability", "operations": "Operations, security, cost", "structure": "Answer structure"}
KINDS = {"grammar": "Grammar", "vocabulary": "Vocabulary", "unclear": "Hard to understand", "natural": "Could sound better"}

MARKET = [
    ("A", "A1–A2", "Not ready yet", "Too early for interviews in English. Build everyday conversation first."),
    ("B1", "B1", "Below the usual minimum", "Can work in teams that mostly write. A live interview for a senior role would be hard."),
    ("B2", "B2", "Meets the common minimum", "The floor in many remote postings. For a senior role it can pass, but C1 is safer."),
    ("C1", "C1", "Strong for hiring", "What senior, lead and client-facing roles often ask for. English stops being the obstacle."),
    ("C2", "C2", "Not a factor", "English is no longer something the interviewer thinks about."),
]
# lists and guides, not single job postings: those expire
SOURCES = [
    ("Council of Europe, spoken language table", "https://www.coe.int/en/web/common-european-framework-reference-languages/table-3-cefr-3.3-common-reference-levels-qualitative-aspects-of-spoken-language-use"),
    ("Open developer jobs, each with the English level it asks for (Djinni)", "https://djinni.co/jobs/category-developers/"),
    ("Levels by seniority (Newline, a software company)", "https://newline.tech/english-for-it-specialist-eng/"),
    ("Levels by tech role (SmallTalk2Me, a vendor)", "https://smalltalk2.me/blog/tpost/how-cefr-levels-work-in-tech-communication"),
]


CALL = "/english-tech-interview"
REPO = "https://github.com/andreluizsecco/english-tech-interview"
RECENT = 5  # how many of the last interviews count for "now"
LANG = "en"  # language being rendered now


def tr(text):
    """Fixed text of the page in the current language."""
    return TEXTS[LANG].get(text, text)


def say(v, lang=None):
    """Text written for this interview: {"en", "pt"}, or a plain string in older reports. Without the language, English."""
    return v.get(lang or LANG) or v.get("en", "") if isinstance(v, dict) else v


def market(level):
    """(range, verdict, explanation) for a CEFR level."""
    for key, rng, verdict, text in MARKET:
        if level.startswith(key):
            return rng, verdict, text


def clarity_band(v):
    """First limits, set with synthetic voices: American ones got 98 and 99, a Brazilian one 87 to 91."""
    return "Clear" if v >= 96 else "Mostly clear" if v >= 92 else "Sometimes hard to understand"


def tech_band(score):
    if score is None:
        return "Not assessed"
    for limit, name in ((4, "Fundamentals missing"), (6, "Mid level"), (7.5, "Solid, close to senior"), (9, "Senior")):
        if score < limit:
            return name
    return "Exceptional"


SKILL = Path(__file__).resolve().parent.parent
UI = SKILL / "assets" / "ui"
try:
    VERSION = (SKILL / "VERSION").read_text(encoding="utf-8").strip()
except OSError:
    VERSION = "?"
STAMP = f'<meta name="generator" content="english-tech-interview {VERSION}">'  # tells which version made a page


def asset(name):
    """CSS and JS are kept as files and copied into each page. A missing file is left out."""
    try:
        return (UI / name).read_text(encoding="utf-8")
    except OSError:
        return ""


# Runs before the first paint. If app.js never starts, "motion" and "js" go away and everything is shown.
JS_FIRST = """
(()=>{const r=document.documentElement,g=k=>{let v=new URLSearchParams(location.search).get(k);if(!v){try{v=localStorage.getItem('eti-'+k)}catch(x){}}return v};
let t=g('theme');if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light';r.dataset.theme=t;
if(/^(pt|es)$/.test(g('lang')))r.dataset.first=g('lang');r.classList.add('js');if(innerWidth>760&&(innerWidth<=1180||g('nav')==='rail'))r.classList.add('rail');
if(!matchMedia('(prefers-reduced-motion:reduce)').matches)r.classList.add('motion');
setTimeout(()=>{if(!window.ETIApp)r.classList.remove('js','motion')},2500)})()
"""

# one set of line icons, 24 x 24
ICONS = {
    "home": '<rect x="3.5" y="3.5" width="7" height="9" rx="1.8"/><rect x="13.5" y="3.5" width="7" height="5" rx="1.8"/><rect x="13.5" y="11.5" width="7" height="9" rx="1.8"/><rect x="3.5" y="15.5" width="7" height="5" rx="1.8"/>',
    "trend": '<path d="M3.5 17.5l5.5-6 4 3.5 7.5-8.5"/><path d="M15.5 6.5h5v5"/>',
    "speech": '<path d="M5.5 4.5h13a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-6.5l-4.5 4v-4h-2a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2z"/><path d="M8 9h8M8 12.5h5"/>',
    "repeat": '<path d="M4 11a7 7 0 0 1 12.4-3.6L19.5 10"/><path d="M19.5 5v5h-5"/><path d="M20 13a7 7 0 0 1-12.4 3.6L4.5 14"/><path d="M4.5 19v-5h5"/>',
    "layers": '<path d="M12 3.5l8.5 4.5-8.5 4.5L3.5 8z"/><path d="M3.5 12.2l8.5 4.5 8.5-4.5"/><path d="M3.5 16.2l8.5 4.3 8.5-4.3"/>',
    "list": '<path d="M9 6.5h11.5M9 12h11.5M9 17.5h11.5"/><path d="M4.2 6.5h.6M4.2 12h.6M4.2 17.5h.6"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="M8.3 12.3l2.6 2.6 4.8-5.3"/>',
    "edit": '<path d="M4 20l1-4.2L15.8 5a1.8 1.8 0 0 1 2.5 0l.7.7a1.8 1.8 0 0 1 0 2.5L8.2 19z"/><path d="M13.7 7.2l3.2 3.2"/>',
    "wave": '<path d="M4 10.5v3M8 7.5v9M12 4.5v15M16 8v8M20 10.5v3"/>',
    "target": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><path d="M12 12h.01"/>',
    "help": '<circle cx="12" cy="12" r="8.5"/><path d="M9.6 9.5a2.5 2.5 0 1 1 3.6 2.3c-.8.4-1.2.9-1.2 1.9"/><path d="M12 16.7h.01"/>',
    "chat": '<path d="M4.5 4.5h9a1.5 1.5 0 0 1 1.5 1.5v5a1.5 1.5 0 0 1-1.5 1.5H8L4.5 15.5z"/><path d="M18 9h.5a1.5 1.5 0 0 1 1.5 1.5v9L16.5 17H11a1.5 1.5 0 0 1-1.5-1.5"/>',
    "back": '<path d="M19.5 12h-15M10.5 6l-6 6 6 6"/>',
    "share": '<path d="M12 14.5v-11M8 7l4-3.8L16 7"/><path d="M7 11H5.5v9.5h13V11H17"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 3v1.5M12 19.5V21M3 12h1.5M19.5 12H21M5.6 5.6l1.1 1.1M17.3 17.3l1.1 1.1M18.4 5.6l-1.1 1.1M6.7 17.3l-1.1 1.1"/>',
    "moon": '<path d="M20 14.2A8.3 8.3 0 0 1 9.8 4 8.3 8.3 0 1 0 20 14.2z"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "panel": '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 4.5v15"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "sound": '<path d="M4.5 9.5v5h3.5l4.5 4v-13l-4.5 4z"/><path d="M16 9a4.2 4.2 0 0 1 0 6M18.5 6.5a7.8 7.8 0 0 1 0 11"/>',
    "down": '<path d="M6 9.5l6 6 6-6"/>',
    "go": '<path d="M9.5 6l6 6-6 6"/>',
    "mic": '<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v2.5"/>',
}
LOGO = ('<rect width="32" height="32" rx="9" fill="#2557c9"/><path d="M9.5 7.5h13a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-6l-5 4.2v-4.2h-2a3 3 0 0 1-3-3v-8a3 3 0 0 1 3-3z" fill="#fff"/>'
        '<path d="M11.5 13v3M16 11v7M20.5 13v3" stroke="#2557c9" stroke-width="2.2" stroke-linecap="round" fill="none"/>')
GITHUB = '<svg class="gh" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>'  # from Simple Icons, CC0
FLAGS = {
    "en": '<svg class="flag" viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="16" fill="#fff"/><path d="M0 1.15h24M0 3.45h24M0 5.75h24M0 8.05h24M0 10.35h24M0 12.65h24M0 14.95h24" stroke="#b9303c" stroke-width="1.15"/>'
          '<rect width="11" height="8.6" fill="#27406f"/><path d="M2 2h.01M5.5 2h.01M9 2h.01M3.7 4.3h.01M7.3 4.3h.01M2 6.6h.01M5.5 6.6h.01M9 6.6h.01" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/></svg>',
    "pt": '<svg class="flag" viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="16" fill="#1d8a47"/><path d="M12 1.9L21.6 8 12 14.1 2.4 8z" fill="#f6cf3a"/><circle cx="12" cy="8" r="3.3" fill="#27406f"/><path d="M8.9 7.3q3.3-.7 6.2 1.5" stroke="#fff" stroke-width=".7" fill="none"/></svg>',
    "es": '<svg class="flag" viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="16" fill="#b9303c"/><rect y="4" width="24" height="8" fill="#f6cf3a"/><rect x="5" y="6" width="3.4" height="4" rx="1" fill="#b9303c"/></svg>',
}


def e(x):
    return escape(str(x), quote=True)


def icon(name, cls=""):
    return f'<svg class="ic {cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def data_json(v):
    return json.dumps(v, ensure_ascii=False).replace("<", "\\u003c")


def page(title, render, info, data=None):
    """render() is called once per language; the reader switches between them on the page. info: what app.js needs."""
    global LANG
    bodies, titles = "", {}
    for LANG in LANGS:
        titles[LANG] = title()
        bodies += f'<div class="lang" data-lang="{LANG}" lang="{"pt-BR" if LANG == "pt" else LANG}"{"" if LANG == "en" else " hidden"}>{render()}</div>'
    LANG = "en"
    blob = "" if data is None else f'<script type="application/json" id="interview-data">{data_json(data)}</script>'
    sprite = "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items())
    script = lambda name: f'<script>{asset(name).replace("</script", "<" + chr(92) + "/script")}</script>'
    mark = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">{LOGO}</svg>'
    names = " ".join(f'data-{k}="{e(v)}"' for k, v in titles.items())
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">{STAMP}<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(titles["en"])}</title><link rel="icon" href="data:image/svg+xml,{quote(mark)}"><script>{JS_FIRST}</script><style>{asset("app.css")}</style><style>{asset("share.css")}</style></head>'
            f'<body {names}><svg class="sprite" aria-hidden="true">{sprite}</svg><div class="splash" aria-hidden="true">{mark}</div>{bodies}'
            f'<script type="application/json" id="eti-page">{data_json(info)}</script>{blob}{script("share.js")}{script("app.js")}</body></html>')


def shell(title, chapters, content, share, back=False):
    """Sidebar, top bar and content. chapters: (id, icon, English name)."""
    links = "".join(f'<a class="nav" href="#{k}-{LANG}" data-sec="{k}" title="{e(tr(n))}">{icon(i)}<span>{e(tr(n))}</span></a>' for k, i, n in chapters)
    home = (f'<a class="nav up" href="../index.html" data-page="../index.html" title="{e(tr("All interviews"))}">{icon("back")}<span>{tr("All interviews")}</span></a>' if back else "")
    flags = "".join(f'<button type="button" data-set="{k}" aria-pressed="{str(k == LANG).lower()}" aria-label="{n}" title="{n}">{FLAGS[k]}</button>' for k, n in (("en", "English"), ("es", "Español"), ("pt", "Português")))
    share_html = (f'<button type="button" class="btn primary share" hidden>{icon("share")}<span>{e(tr(share))}</span></button>' if share else "")
    start = 'href="../index.html" data-page="../index.html"' if back else f'href="#overview-{LANG}"'  # the logo goes to the dashboard
    foot = f'<div class="sidefoot"><span>{tr("Version")} {e(VERSION)}</span><small aria-hidden="true">v{e(VERSION)}</small></div>'
    return f"""<a class="skip" href="#main-{LANG}">{tr("Skip to the content")}</a>
<aside class="side" id="side-{LANG}"><div class="brand"><a {start} aria-label="English Tech Interview, {tr("My interviews")}"><svg viewBox="0 0 32 32" aria-hidden="true">{LOGO}</svg><span><b>English Tech Interview</b><small>{tr("Interview practice")}</small></span></a>
<button type="button" class="iconbtn shut" aria-label="{tr("Close menu")}">{icon("close")}</button></div>
<nav aria-label="{tr("Chapters")}">{home}{links}</nav>{foot}</aside><div class="scrim"></div>
<div class="body"><div class="topbar"><button type="button" class="iconbtn burger" aria-label="{tr("Open menu")}" aria-controls="side-{LANG}" aria-expanded="false">{icon("menu")}</button>
<button type="button" class="iconbtn fold" aria-controls="side-{LANG}" data-open="{tr("Expand menu")}" data-close="{tr("Collapse menu")}">{icon("panel")}</button><p class="where">{e(title)}</p>
<div class="tools"><a class="iconbtn" href="{REPO}" target="_blank" rel="noopener" aria-label="{tr("Project on GitHub")}" title="{tr("Project on GitHub")}">{GITHUB}</a><div class="switch" role="group" aria-label="Language / Idioma">{flags}</div>
<button type="button" class="iconbtn theme" data-dark="{tr("Use dark theme")}" data-light="{tr("Use light theme")}" aria-label="{tr("Theme")}">{icon("sun", "sun")}{icon("moon", "moon")}</button>{share_html}</div></div>
<main id="main-{LANG}" tabindex="-1">{content}</main></div>"""


def chapter(key, title, body, hint=""):
    return (f'<section class="chapter" id="{key}-{LANG}" data-sec="{key}" aria-labelledby="{key}-h-{LANG}"><div class="chead rv"><h2 id="{key}-h-{LANG}">{e(tr(title))}</h2>'
            f'{f"<p>{e(tr(hint))}</p>" if hint else ""}</div>{body}</section>')


def card(body, title="", hint="", cls=""):
    head = (f"<h3>{e(tr(title))}</h3>" if title else "") + (f'<p class="hint">{e(tr(hint))}</p>' if hint else "")
    return f'<div class="card rv {cls}">{head}{body}</div>'


def when(d):
    return datetime.fromisoformat(d["started_at"])


def nice_date(d):
    t = when(d)
    if LANG in DAYS:
        return f"{DAYS[LANG][t.weekday()]}, {t.day} de {MONTHS[LANG][t.month - 1]} de {t.year}, {t:%H:%M}"
    return f"{t:%A}, {t.day} {t:%B %Y}, {t:%H:%M}"


def short_date(d, year=False):
    t = when(d)
    return f"{t.day} {MONTHS[LANG][t.month - 1][:3] if LANG in MONTHS else format(t, '%b')}" + (f" {t.year}" if year else "")


def plain(text):
    return re.sub(r"\[\[|\]\]", "", text)


def compare(said, correct):
    """Mark only the words that changed: red in what was said, green in the correction."""
    a, b = plain(said).split(), plain(correct).split()
    key = lambda w: re.sub(r"^\W+|\W+$", "", w).lower() or w
    sm = SequenceMatcher(None, [key(w) for w in a], [key(w) for w in b], autojunk=False)
    blocks = []  # [changed, a words, b words]
    for tag, a1, a2, b1, b2 in sm.get_opcodes():
        blocks.append([tag != "equal", a[a1:a2], b[b1:b2]])
    if sm.ratio() < .35:
        blocks = [[True, a, b]]
    merged = []
    for n, (ch, x, y) in enumerate(blocks):
        # one unchanged word between two changes reads better as a single change
        if merged and merged[-1][0] and (ch or (len(x) == 1 and n + 1 < len(blocks))):
            merged[-1][1] += x
            merged[-1][2] += y
        else:
            merged.append([ch, list(x), list(y)])
    for n, (ch, x, y) in enumerate(merged[:-1]):
        # when words were only removed, paint the word that now follows, so the fix is visible
        if ch and x and not y and len(merged[n + 1][2]) > 1:
            merged[n + 1][1].insert(0, None)
    red, green = [], []
    removed = {key(w) for ch, x, _ in merged if ch for w in x if w}
    for ch, x, y in merged:
        if not ch:
            if x[0] is None:
                red.append(e(" ".join(x[1:])))
                green.append(f'<mark class="g">{e(y[0])}</mark> {e(" ".join(y[1:]))}')
                continue
            red.append(e(" ".join(x)))
            green.append(e(" ".join(y)))
            continue
        moved = not x and all(key(w) in removed for w in y)
        red.append(f'<mark class="r">{e(" ".join(x))}</mark>' if x else "" if moved else f'<mark class="r gap" title="{e(tr("A word is missing here"))}">&nbsp;?&nbsp;</mark>')
        if y:
            green.append(f'<mark class="g">{e(" ".join(y))}</mark>')
    return " ".join(red), " ".join(green)


def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{e(say(x))}</li>" for x in items) + "</ul>" if items else ""


def checks(items):
    return '<ul class="checks">' + "".join(f"<li>{icon('check')}<span>{e(say(x))}</span></li>" for x in items) + "</ul>" if items else ""


def num(x):
    """Number as written in the current language: 1,234.5 or 1.234,5."""
    if x is None:
        return "–"
    s = f"{x:,.2f}".rstrip("0").rstrip(".") if isinstance(x, float) else f"{x:,}"
    return s.translate(str.maketrans(",.", ".,")) if LANG != "en" else s


def count(v):
    """A number that counts up when it comes into view. The final text is already in the page."""
    return num(v) if v is None else f'<span data-count="{v}">{num(v)}</span>'


def term(text, about, extra=""):
    return f'<span class="term" tabindex="0" title="{e(HELP[about][LANGS.index(LANG)] + extra)}">{e(text)}</span>'


def scale(level):
    """The six levels as one track, filled up to the current one."""
    value, out = LEVELS[level], ""
    for n, x in enumerate(BASE, 1):
        here = level.startswith(x)
        extra = " " + tr("The + means clearly above this level, but not yet solid at the next one.") if here and level.endswith("+") else ""
        fill = max(0, min(1, value - n + 1))
        out += f'<div class="{"on" if here else ""}"><i style="--f:{fill:g};--n:{n - 1}"></i>{term(level if here else x, x, extra)}</div>'
    return f'<div class="scale" role="group" aria-label="{e(level)}, A1–C2">{out}</div>'


def bar(label, value, top, shown, cls="", about=None, note=""):
    """about: key of HELP, explained when the mouse, the keyboard or a finger is on the name."""
    name = term(label, about) if about else e(label)
    return (f'<div class="bar {cls}"><span class="l">{name}{f"<small>{e(note)}</small>" if note else ""}</span>'
            f'<span class="t"><i style="--f:{0 if value is None else value / top:.3f}"></i></span><b>{e(shown)}</b></div>')


def aspect_row(key, value, shown, comment=""):
    segs = "".join(f'<i style="--f:{max(0, min(1, value - n)):.2f};--n:{n}"></i>' for n in range(6))
    return (f'<div class="aspect"><div class="bar six"><span class="l">{term(tr(ASPECTS[key]), ASPECTS[key])}</span><span class="t">{segs}</span><b>{e(shown)}</b></div>'
            f'{f"<p>{e(comment)}</p>" if comment else ""}</div>')


def stats(items):
    out = ""
    for k, v, u in items:
        shown = count(v) if isinstance(v, (int, float)) or v is None else e(v)
        out += f'<div><dt>{e(tr(k))}</dt><dd>{shown}{f"<span class=u>{e(tr(u))}</span>" if u else ""}</dd></div>'
    return f'<dl class="stats">{out}</dl>'


def gauge(kind, label, value, verdict, note=""):
    """Ring of 270 degrees. kind: level (six steps), tech (0 to 10) or clarity (%)."""
    arc = lambda cls, dash, turn, extra="": f'<circle class="{cls}" cx="60" cy="60" r="51" pathLength="360" style="--d:{dash:g};{extra}" transform="rotate({turn} 60 60)"/>'
    if kind == "level":
        v = LEVELS[value]
        rings = "".join(arc("trk", 41, 135 + 45.8 * n) + (arc("val", 41 * max(0, min(1, v - n)), 135 + 45.8 * n, f"--n:{n}") if v > n else "") for n in range(6))
        mid = f"<b>{e(value)}</b>"
    else:
        top, unit = (10, "/10") if kind == "tech" else (100, "%")
        rings = arc("trk", 270, 135) + ("" if not value else arc("val", 270 * min(value / top, 1), 135))
        mid = f"<b>{count(value)}</b><small>{unit if value is not None else ''}</small>"
    return (f'<div class="gauge {kind}"><div class="ring"><svg viewBox="0 0 120 120" aria-hidden="true">{rings}</svg><div class="mid">{mid}</div></div>'
            f'<div class="gt"><h3>{e(tr(label))}</h3><p class="verdict">{e(tr(verdict))}</p>{f"<p>{e(note)}</p>" if note else ""}</div></div>')


def chips(items, cls=""):
    return f'<ul class="chips {cls}">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>" if items else ""


# ---------------------------------------------------------------- report

def fix_card(c, i, attr="data-kind"):
    red, green = compare(c["said"], c["correct"])
    return (f'<article class="fix rv" id="fix-{i}-{LANG}" {attr}="{e(c["kind"])}"><div class="pair">'
            f'<div class="no"><span>{tr("You said")}</span><p lang="en">{red}</p></div>'
            f'<div class="yes"><span>{tr("Better")}</span><p lang="en">{green}</p></div></div>'
            f'<div class="why"><p><b>{tr(KINDS[c["kind"]])}, {tr(c["pattern"])}.</b> {e(say(c["why"]))}</p><a href="#turn-{e(c["turn"])}-{LANG}">{tr("See in the conversation")}</a></div></article>')


def transcript(d, fixes):
    out = []
    for t in d["transcript"]:
        text, spans = t["text"], []
        for i, c in fixes:
            if c["turn"] != t["id"]:
                continue
            toks = re.findall(r"\w+", plain(c["said"]))
            m = re.search(r"\b" + r"\W+".join(map(re.escape, toks)) + r"\b", text, re.I)
            if m and not any(m.start() < b and a < m.end() for a, b, _, _ in spans):
                spans.append((m.start(), m.end(), i, c))
        html, pos = "", 0
        for a, b, i, c in sorted(spans, key=lambda s: s[0]):
            html += e(text[pos:a]) + f'<a href="#fix-{i}-{LANG}" title="{tr("Better")}: {e(plain(c["correct"]))}">{e(text[a:b])}</a>'
            pos = b
        html += e(text[pos:])
        mine = t["id"][0] == "C"
        out.append(f'<div class="turn {"c" if mine else "i"}" id="turn-{e(t["id"])}-{LANG}"><span>{tr("You") if mine else tr("Interviewer")}</span><p lang="en">{html}</p></div>')
    return "".join(out)


def question(q, n):
    sc = q["score"]
    word = tr("not scored") if sc is None else tr("strong" if sc >= 7 else "partial" if sc >= 5 else "weak")
    mood = "none" if sc is None else "good" if sc >= 7 else "warn" if sc >= 5 else "bad"
    kinds = {"intro": "introduction", "experience": "your experience", "concept": "concept", "case": "case", "behavioral": "behaviour"}
    parts = "".join(f'<div class="{k}"><h4>{tr(t)}</h4>{ul(q[k])}</div>' for k, t in
                    (("good", "What was good"), ("wrong", "What was wrong"), ("missing", "What was missing")) if q[k])
    better = f'<div class="model"><h4>{tr("A stronger answer, to practise out loud")}</h4><p lang="en">{e(q["better_answer"])}</p></div>' if q["better_answer"] else ""
    return (f'<details class="card q rv"{" open" if n == 1 else ""}><summary><span class="score {mood}"><b>{num(sc)}</b><small>{word}</small></span>'
            f'<span class="qt"><small>{tr("Question")} {n}, {tr(kinds[q["kind"]])}</small><strong>{e(say(q["question"]))}</strong></span>{icon("down", "chev")}</summary>'
            f'<div class="qb"><h4>{tr("Your answer")}</h4><p>{e(say(q["answer"]))}</p>{f"<div class=parts>{parts}</div>" if parts else ""}{better}</div></details>')


def recorded_note(d):
    if not d["transcript_recorded"]:
        return f'<p class="note">{tr("The recorded log was not available, so this conversation was rebuilt by the interviewer and may not be exact.")}</p>'
    v = d.get("coverage")
    if not v:
        return ""
    text = tr("Recorded from the voice call, line by line: {c} words from you in {cl} lines, {i} words from the interviewer in {il} lines."
              if v["source"] == "voice" else "Recorded from the messages of the session: {c} words from you, {i} words from the interviewer.")
    return f'<p class="hint">{text.format(c=num(v["candidate_words"]), cl=v["candidate_lines"], i=num(v["interviewer_words"]), il=v["interviewer_lines"])}</p>'


def pronunciation(d):
    m, p = d.get("pronunciation"), d["english"].get("pronunciation")
    if not m or not p:
        return ""
    by = {u["said"]: u for u in reversed(m["unclear"])}
    cards = ""
    hear = lambda text, label: f'<button type="button" class="btn small hear" data-say="{e(text)}" hidden>{icon("sound")}{tr(label)}</button>'
    for w in p["words"]:
        u = by.get(w["said"])
        if not u:
            continue
        heard_as = f'<mark class="r sound">{e(u["heard"])}</mark>' if u["heard"] else tr("The same words, but with doubt")
        around = f' <span class="around">({e(u["context"])})</span>' if u["heard"] else ""
        cards += (f'<article class="fix rv"><div class="pair"><div class="no"><span>{tr("Your phrase")}</span><p lang="en">{e(u["before"])} <mark class="r sound">{e(u["said"])}</mark> {e(u["after"])}</p>'
                  f'<span>{tr("It was heard as")}</span><p>{heard_as}{around}</p></div>'
                  f'<div class="yes"><span>{tr("How to say it")}</span><p lang="en"><mark class="g">{e(w["sound"])}</mark></p>'
                  f'<div class="hears">{hear(w["said"], "Hear the word")}{hear(" ".join((u["before"], u["said"], u["after"])), "Hear the phrase")}</div></div></div>'
                  f'<div class="why"><p>{e(say(w["tip"]))}</p><a href="#turn-{e(u["turn"])}-{LANG}">{tr("See in the conversation")}</a></div></article>')
    table = f'<h3 class="lead rv">{tr("Phrases to say again")}</h3><div class="fixes" data-limit="8">{cards}</div>' if cards else ""
    numbers = [("Unclear words per 100", m["unclear_per_100"], "")]
    if m["words_per_minute"] is not None:
        numbers += [("Speaking pace", m["words_per_minute"], "words per minute"), ("Long pauses", m["pauses_per_minute"], "per minute")]
    body = (card(f'<div class="split">{gauge("clarity", "Clarity of speech", m["clarity"], clarity_band(m["clarity"]))}<div><p>{e(say(p["comment"]))}</p>{stats(numbers)}</div></div>')
            + table + f'<p class="hint rv">{tr("The model can also miss a word because of noise or a rare term, so say it again out loud before you worry. It does not judge your accent.")}</p>')
    return chapter("pronunciation", "Pronunciation", body, "How clearly a speech model on this computer understood you. It is not part of the level above.")


def market_table(level):
    rows = "".join(f'<tr{" class=here" if level.startswith(k) else ""}><td><b>{r}</b></td><td>{tr(v)}</td><td>{tr(t)}</td></tr>' for k, r, v, t in MARKET)
    links = ", ".join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(tr(n))}</a>' for n, u in SOURCES)
    return card(f'<div class="scroll"><table class="market"><thead><tr><th>{tr("Level")}</th><th>{tr("For hiring")}</th><th>{tr("What it means")}</th></tr></thead><tbody>{rows}</tbody></table></div><p class="hint after">{tr("Sources")}: {links}</p>',
                "What companies usually ask for",
                "There is no official pass mark: each company sets its own. This is a guide for senior tech roles, based on open job postings and company guides.")


def report_body(d, profile):
    en, te, c = d["english"], d["technical"], d["computed"]
    _, verdict, text = market(c["level"])
    fixes = list(enumerate(en["corrections"], 1))
    sure = [(i, x) for i, x in fixes if not x.get("maybe_stt")]
    maybe = [(i, x) for i, x in fixes if x.get("maybe_stt")]
    kinds = Counter(x["kind"] for _, x in sure)
    pats = Counter(x["pattern"] for _, x in sure if x["kind"] != "natural")
    who, m, focus = d.get("interviewer"), d.get("pronunciation"), d.get("focus") or {}
    meta = nice_date(d) + (f", {c['minutes']} min" if c["minutes"] else "") + (f", {tr('with')} {who['name']}, {who['role']}" if who else "")

    filters = ""
    if len(kinds) > 1:
        filters = (f'<div class="filters rv" role="group" aria-label="{tr("Filter corrections")}"><button type="button" aria-pressed="true" data-k="all">{tr("All")} <b>{len(sure)}</b></button>'
                   + "".join(f'<button type="button" aria-pressed="false" data-k="{k}">{tr(KINDS[k])} <b>{kinds[k]}</b></button>' for k in KINDS if kinds[k]) + "</div>")
    pat_html = ""
    if pats:
        top = max(pats.values())
        pat_html = card('<div class="bars two">' + "".join(bar(tr(p).capitalize(), n, top, n, "err") for p, n in pats.most_common(6)) + "</div>", "Where the mistakes are")
    maybe_html = "" if not maybe else (
        f'<details class="card maybe rv"><summary><strong>{tr("Maybe not your mistakes")} ({len(maybe)})</strong>{icon("down", "chev")}</summary><p class="hint">'
        f'{tr("These look like speech recognition errors. They are not counted. Check whether you really said them.")}</p>'
        + "".join(fix_card(x, i, "data-maybe") for i, x in maybe) + "</details>")
    prov = (f'<p class="note rv">{tr("You spoke fewer than 150 words, so this level is only provisional. It is left out of the averages in your history.")}</p>'
            if c["provisional"] else "")
    numbers = [("Words you spoke", c["words"], ""), ("Different words", c["unique_words"], ""), ("Average answer", c["words_per_answer"], "words"),
               ("Mistakes", c["errors"], ""), ("Mistakes per 100 words", c["errors_per_100"], "")]
    if c.get("fillers_per_100") is not None:
        numbers.append(("Hesitations per 100 words", c["fillers_per_100"], '"uh", "you know"'))
    gauges = gauge("level", "English level", c["level"], verdict) + gauge("tech", "Technical score", c["tech_score"], tech_band(c["tech_score"]))
    if m:
        gauges += gauge("clarity", "Clarity of speech", m["clarity"], clarity_band(m["clarity"]))
    vocab = "".join(f'<div class="word"><dt lang="en">{e(v["term"])}</dt><dd>{e(say(v["meaning"]))}<i lang="en">{e(v["example"])}</i></dd></div>' for v in en["vocabulary"])
    practice = "".join(f'<li><h4>{e(say(p["title"]))}</h4><p>{e(say(p["how"]))}</p></li>' for p in en["practice"])
    study = "".join(f"<li><b>{e(say(s['topic']))}</b><span>{e(say(s['why']))}</span></li>" for s in te["study"])
    skills = "".join(bar(tr(DIMS[k]), te["dimensions"][k], 10, num(te["dimensions"][k]), "tech", DIMS[k]) for k in DIMS)

    note = f'<p class="hint after">{tr("The explanations written for this interview are in English.")}</p>' if LANG == "es" and "es" not in d["summary"] else ""
    intro = (f'<section class="chapter first" id="summary-{LANG}" data-sec="summary"><div class="rv"><p class="meta">{e(meta)}</p><h1 class="title">{e(say(d["title"]))}</h1><p class="sum">{e(say(d["summary"]))}</p>'
             f'{chips([tr(a) for a in d["areas"]])}{chips(focus.get("technologies") or [], "soft")}{note}</div>'
             f'{card(f"<div class=gauges>{gauges}</div>")}{prov}{card(stats(numbers), cls="flat")}</section>')
    english = chapter("english", "English level",
                      card(f'<div class="levelhead"><div class="big">{e(c["level"])}</div><div><p class="verdict">{tr(verdict)}</p><p>{tr(text)}</p></div></div>{scale(c["level"])}')
                      + f'<div class="grid two">{card("<p>" + e(say(en["level_rationale"])) + "</p>", "Why this level")}{card("<p>" + e(say(en["next_level"])) + "</p>", "What separates you from the next one")}</div>'
                      + card('<div class="aspects">' + "".join(aspect_row(k, LEVELS[en["aspects"][k]["level"]], en["aspects"][k]["level"], say(en["aspects"][k]["comment"])) for k in ASPECTS) + "</div>",
                             "The five aspects of spoken English", "The overall level is the average of these, and never more than one level above the weakest.")
                      + market_table(c["level"]))
    good = ""
    if en["strengths"] or te["strengths"]:
        good = chapter("good", "What went well", '<div class="grid two">' + (card(checks(en["strengths"]), "In your English") if en["strengths"] else "")
                       + (card(checks(te["strengths"]), "In your technical answers") if te["strengths"] else "") + "</div>")
    fixes_html = (f'<div class="fixes" data-limit="10">{"".join(fix_card(x, i) for i, x in sure)}</div>' if sure else card(f"<p>{tr('No mistakes were recorded.')}</p>"))
    corrections = chapter("corrections", "Corrections", pat_html + filters + fixes_html + maybe_html,
                          "Red is what was wrong or weak. Green is what to say instead. A red question mark shows a missing word.")
    pron = pronunciation(d)
    practise = ""
    if practice or vocab:
        practise = chapter("practice", "Practice", '<div class="grid two">' + (card(f'<ol class="steps">{practice}</ol>', "Practise this next") if practice else "")
                           + (card(f'<dl class="words">{vocab}</dl>', "Words to add") if vocab else "") + "</div>")
    technical = chapter("technical", "Technical", card(f'<div class="split">{gauge("tech", "Technical score", c["tech_score"], tech_band(c["tech_score"]))}<div><p>{e(say(te["summary"]))}</p></div></div>')
                        + f'<div class="grid two">{card(f"<div class=bars>{skills}</div>", "By skill", "A dash means the interview did not cover it.")}'
                        + (card(f'<ul class="study">{study}</ul>', "What to study") if study else "") + "</div>")
    qs = ""
    if te["questions"]:
        qs = chapter("questions", "Questions", "".join(question(q, i) for i, q in enumerate(te["questions"], 1)),
                     "The final score is half the average of these and half the average of the skills above.")
    talk = chapter("conversation", "Conversation", f'<div class="card talk rv">{recorded_note(d)}<div class="turns">{transcript(d, fixes)}</div></div>', "Parts in red link to their correction.")
    parts = [("summary", "home", "Summary", intro), ("english", "speech", "English level", english), ("good", "check", "What went well", good), ("corrections", "edit", "Corrections", corrections),
             ("pronunciation", "wave", "Pronunciation", pron), ("practice", "target", "Practice", practise), ("technical", "layers", "Technical", technical),
             ("questions", "help", "Questions", qs), ("conversation", "chat", "Conversation", talk)]
    foot = (f'<footer>{tr("The levels and scores are AI estimates made from the text of the conversation, not an official certificate.")} '
            f'{tr("The recording was measured on this computer and then deleted.") if m else tr("Pronunciation, accent and speed are not assessed.")}</footer>')
    return shell(say(d["title"]), [p[:3] for p in parts if p[3]], "".join(p[3] for p in parts) + foot, "Share this interview", back=True)


def level_aspects(d):
    return {k: LEVELS[d["english"]["aspects"][k]["level"]] for k in ASPECTS}


def report(d, profile=None):
    c, both = d["computed"], lambda v: {k: say(v, k) for k in LANGS}
    share = {"kind": "interview", "name": (profile or {}).get("name") or "", "level": c["level"], "aspects": level_aspects(d), "tech": c["tech_score"],
             "clarity": (d.get("pronunciation") or {}).get("clarity"), "words": c["words"], "minutes": c["minutes"], "date": d["started_at"][:10],
             "title": both(d["title"]), "areas": {k: [TEXTS[k].get(a, a) for a in d["areas"]] for k in LANGS}}
    return page(lambda: f"{say(d['title'])}, {when(d):%Y-%m-%d %H:%M}", lambda: report_body(d, profile or {}), {"share": share}, d)


# ---------------------------------------------------------------- history

def line_chart(points, top, ticks, title, cls="", hint=""):
    """points: (short date, value, value as text, details). ticks: (value, label). HTML and SVG in per cent, so the text keeps its size at any width."""
    n = len(points)
    xs = [100 * i / (n - 1) if n > 1 else 50 for i in range(n)]
    ys = [100 - 100 * p[1] / top for p in points]
    line = " ".join(f"{x:.2f},{y:.2f}" for x, y in zip(xs, ys))
    grid = "".join(f'<span class="gl" style="top:{100 - 100 * v / top:.2f}%"><em>{e(t)}</em></span>' for v, t in ticks)
    svg = ("" if n < 2 else f'<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polygon points="0,100 {line} 100,100"/><polyline points="{line}"/></svg>')
    dots = "".join(f'<i class="dot{" last" if i == n - 1 else ""}" style="left:{xs[i]:.2f}%;top:{ys[i]:.2f}%;--n:{i / max(n - 1, 1):.2f}" data-v="{e(p[2])}" data-t="{e(p[3])}"></i>' for i, p in enumerate(points))
    shown = min(n, 5)
    marks = sorted({round(i * (n - 1) / max(shown - 1, 1)) for i in range(shown)})
    dates = "".join(f'<span class="xt{" inner" if 0 < i < n - 1 else ""}" style="left:{xs[i]:.2f}%">{e(points[i][0])}</span>' for i in marks)
    label = f'{tr(title)}: {points[0][2]} ({points[0][0]})' + (f' – {points[-1][2]} ({points[-1][0]})' if n > 1 else "")
    one = f'<p class="hint after">{tr("The line starts with your second interview.")}</p>' if n == 1 else ""
    return card(f'<div class="plot{" many" if n > 30 else " some" if n > 14 else ""}" tabindex="0" role="img" aria-label="{e(label)}"><div class="area">{grid}{svg}<i class="cross"></i>{dots}'
                f'<b class="end" style="left:{xs[-1]:.2f}%;top:{ys[-1]:.2f}%">{e(points[-1][2])}</b>{dates}</div></div>{one}', title, hint, cls)


def avg(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def to_level(v):
    return max((l for l in LEVELS if LEVELS[l] <= v + 0.2), key=LEVELS.get, default="A1")


def activity(dates, today):
    """Days in a row and totals. app.js calculates the same again when the page is opened, maybe days later."""
    days = sorted(set(dates))
    best = run = 0
    for i, x in enumerate(days):
        run = run + 1 if i and x - days[i - 1] == timedelta(1) else 1
        best = max(best, run)
    alive = bool(days) and (today - days[-1]).days <= 1
    monday = today - timedelta(today.weekday())
    return {"streak": run if alive else 0, "best": best, "week": sum(monday <= x <= today for x in dates),
            "month": sum((x.year, x.month) == (today.year, today.month) for x in dates), "year": sum(x.year == today.year for x in dates)}


def one_or_many(n, one, many):
    return f"{num(n)} {tr(one if n == 1 else many)}"


def hello(profile):
    name = (profile.get("name") or "").strip()
    return f'<h1 class="hello" data-name="{e(name)}">{tr("Hello")}{", " + e(name) if name else ""}</h1>'


def preferences(profile):
    topics = [t for t in profile.get("topics") or [] if t != "default"]
    items = [tr(t) for t in topics] + list(profile.get("technologies") or [])
    return f'<div class="focus"><span>{tr("Your focus")}</span>{chips(items)}</div>' if items else ""


def empty_body(profile):
    steps = "".join(f"<li><h4>{tr(a)}</h4><p>{tr(b).replace(CALL, f'<b class=call>{CALL}</b>')}</p></li>" for a, b in (
        ("Open your coding agent", "The one where this skill is installed, on a computer with a microphone."),
        ("Ask for an interview", "Say or type “let's do a mock interview”, or run /english-tech-interview. You can name a topic, leave it to the interviewer, or give a real job posting: a link, the description pasted in the chat, a PDF or another file with the requirements."),
        ("Talk, then finish", "Answer out loud, in English. When you have had enough, say “let's finish the interview”.")))
    body = (f'<section class="chapter first" id="overview-{LANG}" data-sec="overview"><div class="rv">{hello(profile)}<p class="sum">{tr("Your progress will be shown here after your first interview.")}</p>{preferences(profile)}</div>'
            f'<div class="card empty rv"><div class="emptyart">{icon("mic")}<i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><div><h2>{tr("How to begin")}</h2><ol class="steps">{steps}</ol></div></div></section>')
    return shell(tr("My interviews"), [("overview", "home", "Overview")], body, None)


def index_body(items, profile):
    if not items:
        return empty_body(profile)
    ok = [d for d in items if not d["computed"]["provisional"]]
    base = ok or items
    recent = base[-RECENT:]
    now = to_level(avg([d["computed"]["level_value"] for d in recent]))
    best = max((d["computed"]["level"] for d in base), key=LEVELS.get)
    tech = [d for d in items if d["computed"]["tech_score"] is not None]
    heard = [d for d in items if d.get("pronunciation")]
    mins = sum(d["computed"]["minutes"] or 0 for d in items)
    total = sum(d["computed"]["words"] for d in items)
    days = len({when(d).date() for d in items})
    _, verdict, text = market(now)
    r1 = lambda v: None if v is None else round(v, 1)
    e100 = lambda d: d["computed"]["errors_per_100"]
    clarity = lambda d: d["pronunciation"]["clarity"]
    score = lambda d: d["computed"]["tech_score"]
    link = lambda f, inner: f'<a href="{e(f)}" data-page="{e(f)}">{inner}</a>'
    act = activity([when(d).date() for d in items], datetime.now().date())

    trend = ""
    if len(base) > 1:
        ch = base[-1]["computed"]["level_value"] - base[0]["computed"]["level_value"]
        trend = ("You are above your first interview." if ch > .2 else "You are below your first interview." if ch < -.2
                 else "You are at the same level as in your first interview.")
    dist = Counter(d["computed"]["level"][:2] for d in base)
    pats, seen, example = Counter(), defaultdict(set), {}
    for d in items:
        for c in d["english"]["corrections"]:
            if not c.get("maybe_stt") and c["kind"] != "natural":
                pats[c["pattern"]] += 1
                seen[c["pattern"]].add(d["file"])
                example[c["pattern"]] = (c, d["file"])
    areas = defaultdict(list)
    for d in tech:
        for a in d["areas"]:
            areas[a].append(score(d))
    aspects = {k: avg([level_aspects(d)[k] for d in recent]) for k in ASPECTS}
    weakest = min(aspects, key=aspects.get)
    last_tech = r1(avg([score(d) for d in tech[-RECENT:]]))
    last_clear = r1(avg([clarity(d) for d in heard[-RECENT:]]))
    upto = lambda n: tr("Average of the last {n}").format(n=n) if n > 1 else tr("From one interview")

    # overview
    sub = (f'{one_or_many(len(items), "interview", "interviews")} {tr("on")} {one_or_many(days, "day", "days")}, '
           f'{f"{mins // 60} h " if mins >= 60 else ""}{mins % 60} min {tr("of practice")}, {num(total)} {tr("words spoken")}.')
    gauges = (gauge("level", "English level", now, verdict, upto(len(recent))) + gauge("tech", "Technical score", last_tech, tech_band(last_tech), upto(min(len(tech), RECENT)) if tech else "")
              + (gauge("clarity", "Clarity of speech", last_clear, clarity_band(last_clear), upto(min(len(heard), RECENT))) if heard else ""))
    tile = lambda k, name: f'<div><dt>{tr(name)}</dt><dd data-act="{k}">{act[k]}</dd></div>'
    week = "".join(f"<li><i></i><span>{x}</span></li>" for x in {"en": "MTWTFSS", "pt": "STQQSSD", "es": "LMMJVSD"}[LANG])
    overview = (f'<section class="chapter first" id="overview-{LANG}" data-sec="overview"><div class="rv">{hello(profile)}<p class="sum">{sub}</p><p class="sum">{tr("Last interview")}: {nice_date(items[-1])}</p>{preferences(profile)}</div><div class="top">'
                f'<div class="card streak rv"><h3>{tr("Current streak")}</h3><p class="run"><b data-act="streak">{act["streak"]}</b><span data-act-word>{tr("day" if act["streak"] == 1 else "days in a row")}</span></p>'
                f'<ol class="week" aria-hidden="true">{week}</ol><p class="say"></p><p class="bestrun">{tr("Best streak")}: <b data-act="best">{act["best"]}</b></p></div>'
                f'{card(f"<div class=gauges>{gauges}</div>", "Where you are now", cls="nowcard")}</div>'
                + card(f'<div class="actrow"><dl class="stats">{tile("week", "This week")}{tile("month", "This month")}{tile("year", "This year")}<div><dt>{tr("Total")}</dt><dd>{len(items)}</dd></div></dl></div>'
                       f'<div class="cal" role="img" aria-label="{tr("Calendar of the days with an interview")}"></div>', "Interviews done", cls="activity") + "</section>")

    # progress
    tip = lambda d: f"{short_date(d, True)}, {say(d['title'])}"
    lv = [(short_date(d), LEVELS[d["computed"]["level"]], d["computed"]["level"], tip(d)) for d in base]
    er = [(short_date(d), e100(d), num(e100(d)), tip(d)) for d in base]
    etop = int(max(5, max(p[1] for p in er)) + 4.999) // 5 * 5
    charts = line_chart(lv, 6, [(LEVELS[b], b) for b in BASE], "Level over time", "wide") + line_chart(er, etop, [(0, "0"), (etop / 2, num(etop / 2)), (etop, str(etop))], "Mistakes per 100 words", "", "Lower is better.")
    if heard:
        cl = [(short_date(d), clarity(d), num(clarity(d)) + "%", tip(d)) for d in heard]
        charts += line_chart(cl, 100, [(0, "0"), (50, "50"), (100, "100")], "Clarity of speech", "teal", "How much of your speech was understood, in %.")
    progress = chapter("progress", "My progress", f'<div class="grid two">{charts}</div>', trend)

    # English
    last = lambda n: tr("last {n}").format(n=n) if n > 1 else ""
    english = [("Best level", best, ""), ("Weakest aspect", tr(ASPECTS[weakest]), ""), ("Mistakes per 100 words", r1(avg([e100(d) for d in recent])), last(len(recent))),
               ("Average answer", round(avg([d["computed"]["words_per_answer"] for d in base])), "words")]
    if heard:
        english.append(("Clarity of speech", num(last_clear) + "%", last(min(len(heard), RECENT))))
    out = len(items) - len(ok)
    left_out = f'<p class="hint after">{num(out)} {tr("provisional not counted (fewer than 150 words)." if out == 1 else "provisional ones not counted (fewer than 150 words).")}</p>' if ok and out else ""
    english_part = chapter("english", "English level",
                           card(f'<div class="levelhead"><div class="big">{now}</div><div><p class="verdict">{tr(verdict)}</p><p>{tr(text)}</p><p class="hint">{tr("Your current level, from your most recent scored interviews (up to 5).")}</p></div></div>{scale(now)}')
                           + card(stats(english), cls="flat")
                           + f'<div class="grid two">{card("<div class=aspects>" + "".join(aspect_row(k, aspects[k], to_level(aspects[k])) for k in ASPECTS) + "</div>", "The five aspects", "Average of the most recent interviews (up to 5).")}'
                           + card('<div class="bars short">' + "".join(bar(b, dist[b], max(dist.values()), dist[b], about=b) for b in BASE) + f"</div>{left_out}", "Interviews at each level") + "</div>")

    # mistakes
    top_pat, mist = max(pats.values()) if pats else 1, ""
    for p, n in pats.most_common(8):
        c, f = example[p]
        red, green = compare(c["said"], c["correct"])
        note = tr("in {a} of {b} interviews").format(a=len(seen[p]), b=len(items)) if len(items) > 1 else ""
        mist += (f'<li class="rv">{bar(tr(p).capitalize(), n, top_pat, n, "err", note=note)}<div class="ex"><p lang="en">{red}</p>{icon("go")}<p lang="en">{green}</p></div>'
                 f'<a class="open" href="{e(f)}" data-page="{e(f)}" title="{e(tr("Open the interview"))}" aria-label="{e(tr("Open the interview"))}">{icon("go")}</a></li>')
    mistakes = chapter("mistakes", "Recurring mistakes", f'<ul class="mistakes card">{mist}</ul>' if mist else card(f"<p>{tr('None recorded.')}</p>"), "The total of each kind, with your most recent example.")

    # technical
    if tech:
        study = []
        for d in reversed(tech):
            for s in d["technical"]["study"]:
                if say(s["topic"], "en").lower() not in {say(x[0], "en").lower() for x in study}:
                    study.append((s["topic"], d["file"]))
        dims = {k: avg([d["technical"]["dimensions"][k] for d in tech]) for k in DIMS}
        numbers = [("Average of all", r1(avg([score(d) for d in tech])), "/10"), ("Best", max(score(d) for d in tech), "/10"),
                   ("Questions answered", sum(1 for d in tech for q in d["technical"]["questions"] if q["score"] is not None), ""), ("Areas covered", len(areas), "")]
        te = [(short_date(d), score(d), num(score(d)), tip(d)) for d in tech]
        by_area = sorted(areas.items(), key=lambda t: avg(t[1]))[:10]
        body = (card(f'<div class="split">{gauge("tech", "Technical score", last_tech, tech_band(last_tech))}<div><p>{tr("Average of your most recent scored interviews (up to 5).")}</p>{stats(numbers)}</div></div>')
                + f'<div class="grid two">{line_chart(te, 10, [(0, "0"), (5, "5"), (10, "10")], "Score over time", "orange")}'
                + card('<div class="bars">' + "".join(bar(tr(DIMS[k]), dims[k], 10, num(r1(dims[k])), "tech", DIMS[k]) for k in DIMS) + "</div>", "Average by skill")
                + card('<div class="bars">' + "".join(bar(tr(a), avg(v), 10, num(r1(avg(v))), "tech") for a, v in by_area) + "</div>", "Average by area", "Weakest first.")
                + (card('<ul class="links">' + "".join(f"<li>{link(f, f'<span>{e(say(t))}</span>' + icon('go'))}</li>" for t, f in study[:8]) + "</ul>", "Topics to study", "From your most recent interviews.") if study else "") + "</div>")
    else:
        body = card(f"<p>{tr('No technical answers were scored yet.')}</p>")
    technical = chapter("technical", "Technical", body)

    # list
    names = sorted({a for d in items for a in d["areas"]}, key=tr)
    options = "".join(f'<option value="{e(a)}">{e(tr(a))}</option>' for a in names)
    controls = (f'<div class="find rv"><label class="search">{icon("search")}<input type="search" placeholder="{tr("Search by title, subject or date")}" aria-label="{tr("Search by title, subject or date")}"></label>'
                f'<label class="pick"><select aria-label="{tr("Filter by area")}"><option value="">{tr("All areas")}</option>{options}</select>{icon("down")}</label><p class="found" role="status"></p></div>' if len(items) > 1 else "")
    cell = lambda name, value, cls="": f'<td class="n {cls}" data-l="{e(tr(name))}">{value}</td>'
    rows = "".join(
        f'<tr data-areas="{e("|".join(d["areas"]))}"><td class="n date" data-l="{tr("Date")}"><b>{short_date(d)}</b><small>{when(d).year}, {when(d):%H:%M}</small></td>'
        f'<td class="what">{link(d["file"], e(say(d["title"])))}<p>{e(say(d["summary"]))}</p>{chips([tr(a) for a in d["areas"]])}</td>'
        + cell("English", f'<b>{e(d["computed"]["level"])}</b>' + (f"<small>{tr('provisional')}</small>" if d["computed"]["provisional"] else ""))
        + cell("Technical", f"<b>{num(score(d))}</b>") + cell("Mistakes per 100 words", num(e100(d)))
        + (cell("Clarity", num(clarity(d)) + "%" if d.get("pronunciation") else "–") if heard else "") + cell("Min", num(d["computed"]["minutes"])) + "</tr>"
        for d in reversed(items))
    heads = ["Date", "Interview", "English", "Technical", "Mistakes per 100 words"] + (["Clarity"] if heard else []) + ["Min"]
    everything = chapter("interviews", "All interviews", controls + f'<div class="card listcard rv"><table class="list"><thead><tr>{"".join(f"<th>{tr(h)}</th>" for h in heads)}</tr></thead><tbody data-limit="20">{rows}</tbody></table>'
                         f'<p class="nothing" hidden>{tr("No interview matches. Try another word or area.")}</p></div>')

    return shell(tr("My interviews"), [("overview", "home", "Overview"), ("progress", "trend", "My progress"), ("english", "speech", "English level"), ("mistakes", "repeat", "Recurring mistakes"),
                                       ("technical", "layers", "Technical"), ("interviews", "list", "All interviews")],
                 overview + progress + english_part + mistakes + technical + everything + f'<footer>{tr("Calculated from the interview files in this folder.")}</footer>', "Share my progress")


def index(items, profile=None):
    profile, info = profile or {}, {"dates": [d["started_at"][:10] for d in items]}
    if items:
        ok = [d for d in items if not d["computed"]["provisional"]] or items
        recent, pick = ok[-RECENT:], lambda xs: None if avg(xs) is None else round(avg(xs), 1)
        info["share"] = {
            "kind": "progress", "name": profile.get("name") or "", "level": to_level(avg([d["computed"]["level_value"] for d in recent])),
            "aspects": {k: round(avg([level_aspects(d)[k] for d in recent]), 2) for k in ASPECTS},
            "tech": pick([d["computed"]["tech_score"] for d in items if d["computed"]["tech_score"] is not None][-RECENT:]),
            "clarity": pick([d["pronunciation"]["clarity"] for d in items if d.get("pronunciation")][-RECENT:]),
            "words": sum(d["computed"]["words"] for d in items), "minutes": sum(d["computed"]["minutes"] or 0 for d in items) or None, "date": items[-1]["started_at"][:10],
            "interviews": len(items), "levels": [{"date": d["started_at"][:10], "value": LEVELS[d["computed"]["level"]]} for d in ok]}
    return page(lambda: tr("My interviews"), lambda: index_body(items, profile), info)
