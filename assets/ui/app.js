/* Behaviour of the report and of the history page. Copied into each page by scripts/pages.py. No dependencies. */
(function () {
  "use strict";
  const root = document.documentElement, body = document.body, calm = matchMedia("(prefers-reduced-motion:reduce)");
  const all = (sel, from) => [...(from || document).querySelectorAll(sel)];
  const make = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  const info = JSON.parse(document.getElementById("eti-page").textContent);
  const LOCALE = { en: "en-US", pt: "pt-BR", es: "es-AR" };  // es-AR writes numbers as 1.234,5, like the page
  const lang = () => root.lang.slice(0, 2);
  const T = {
    en: {
      morning: "Hello", afternoon: "Hello", evening: "Hello", run: ["day", "days in a row"],
      today: "You practised today. Well done.", keep: "An interview today makes it {n} days.", back: "The next interview starts a new one.",
      none: "No interview", many: ["{n} interview", "{n} interviews"], less: "Less", more: "More", all: "Show all {n}", talk: "Show the whole conversation",
      found: ["{n} interview", "{n} interviews"], months: "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ")
    },
    pt: {
      morning: "Olá", afternoon: "Olá", evening: "Olá", run: ["dia", "dias seguidos"],
      today: "Você já praticou hoje. Muito bem.", keep: "Uma entrevista hoje e você chega a {n} dias.", back: "A próxima entrevista começa uma nova.",
      none: "Nenhuma entrevista", many: ["{n} entrevista", "{n} entrevistas"], less: "Menos", more: "Mais", all: "Mostrar todas as {n}", talk: "Mostrar a conversa inteira",
      found: ["{n} entrevista", "{n} entrevistas"], months: "jan fev mar abr mai jun jul ago set out nov dez".split(" ")
    },
    es: {
      morning: "Hola", afternoon: "Hola", evening: "Hola", run: ["día", "días seguidos"],
      today: "Ya practicaste hoy. Muy bien.", keep: "Una entrevista hoy y llegas a {n} días.", back: "La próxima entrevista empieza una nueva.",
      none: "Ninguna entrevista", many: ["{n} entrevista", "{n} entrevistas"], less: "Menos", more: "Más", all: "Mostrar las {n}", talk: "Mostrar toda la conversación",
      found: ["{n} entrevista", "{n} entrevistas"], months: "ene feb mar abr may jun jul ago sep oct nov dic".split(" ")
    }
  };
  const plural = (pair, n) => pair[n === 1 ? 0 : 1].replace("{n}", n);
  const keep = (k, v) => { try { localStorage.setItem(k, v); } catch (x) { /* not allowed here */ } };
  const safe = f => { try { f(); } catch (x) { console.error(x); } };  // one broken part must not stop the others

  /* ---------- theme and language: kept here and passed on in the links ---------- */

  // the sidebar: "rail" or "wide" when the reader chose it on a large screen
  let nav = new URLSearchParams(location.search).get("nav");
  if (!nav) try { nav = localStorage.getItem("eti-nav"); } catch (x) { /* not allowed here */ }
  if (nav !== "rail" && nav !== "wide") nav = null;
  function sync(save) {
    const q = "?lang=" + lang() + "&theme=" + root.dataset.theme + (nav ? "&nav=" + nav : "");
    all("a[data-page]").forEach(a => { a.href = a.dataset.page + q; });
    all(".theme").forEach(b => { const t = root.dataset.theme === "dark" ? b.dataset.light : b.dataset.dark; b.setAttribute("aria-label", t); b.dataset.tip = t; });
    if (save) try { history.replaceState(null, "", q + location.hash); } catch (x) { /* some browsers refuse it for files */ }
  }
  function setLang(l, save) {
    const y = place();
    all(".lang").forEach(d => { d.hidden = d.dataset.lang !== l; });
    root.lang = l === "pt" ? "pt-BR" : l;
    document.title = body.dataset[l];
    all(".switch [data-set]").forEach(b => b.setAttribute("aria-pressed", b.dataset.set === l));
    if (save) { keep("eti-lang", l); hideTip(); }
    sync(save);
    if (save && y) { const s = page().querySelector('.chapter[data-sec="' + y[0] + '"]'); if (s) scrollTo({ top: s.offsetTop + y[1] * s.offsetHeight, behavior: "instant" }); }
    layout();
  }
  const page = () => document.querySelector(".lang:not([hidden])");
  /** Where the reader is: chapter and how far into it, because the languages have different heights. */
  function place() {
    const y = scrollY, s = all(".chapter", page()).filter(c => c.offsetTop <= y).pop();
    return s && y ? [s.dataset.sec, (y - s.offsetTop) / s.offsetHeight] : null;
  }
  all(".switch [data-set]").forEach(b => b.addEventListener("click", () => {
    setLang(b.dataset.set, true);
    page().querySelector(".switch [data-set=" + b.dataset.set + "]").focus({ preventScroll: true });
  }));
  all(".theme").forEach(b => b.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    keep("eti-theme", root.dataset.theme);
    sync(true);
    if (b.matches(":hover,:focus-visible")) showTip(b, b.dataset.tip);
  }));

  /* ---------- tooltip: one for the page, never cut by a card ---------- */

  const tt = make("div", "tt"), live = make("div", "live");
  tt.id = "eti-tip"; tt.setAttribute("role", "tooltip"); live.setAttribute("aria-live", "polite");
  body.append(tt, live);
  let tipOn = null;
  function showTip(el, text, strong, x, y) {
    if (tipOn && tipOn !== el) hideTip();
    tt.textContent = "";
    if (strong) tt.append(make("b", "", strong));
    tt.append(text);
    const r = el.getBoundingClientRect(), side = el.matches(".nav") && innerWidth > 760, w = tt.offsetWidth, h = tt.offsetHeight;
    if (x == null) { x = r.left + r.width / 2; y = r.top; }
    let left = side ? r.right + 12 : x - w / 2, top = side ? r.top + r.height / 2 - h / 2 : y - h - 10;
    if (top < 8) top = (el.matches(".plot") ? y : r.bottom) + 12;
    tt.style.left = Math.max(12, Math.min(innerWidth - w - 12, left)) + "px";
    tt.style.top = Math.max(8, Math.min(innerHeight - h - 8, top)) + "px";
    tt.classList.add("show");
    tipOn = el;
    if (el.matches(".term")) el.setAttribute("aria-describedby", tt.id);
  }
  function hideTip() {
    tt.classList.remove("show");
    if (tipOn) tipOn.removeAttribute("aria-describedby");
    tipOn = null;
  }
  all("[title]").forEach(el => { if (el.closest(".sprite")) return; el.dataset.tip = el.title; if (el.matches(".gap")) el.setAttribute("aria-label", el.title); el.removeAttribute("title"); });
  const tipped = t => t.closest && t.closest("[data-tip]");
  // the names are already visible in the open sidebar and in the mobile menu
  const needed = el => !el.matches(".nav") || (innerWidth > 760 && root.classList.contains("rail"));
  document.addEventListener("pointerover", ev => { const el = tipped(ev.target); if (el && needed(el)) showTip(el, el.dataset.tip); else if (tipOn && !tipOn.matches(".plot")) hideTip(); });
  document.addEventListener("focusin", ev => { const el = tipped(ev.target); if (el && el.matches(":focus-visible,.term") && needed(el)) showTip(el, el.dataset.tip); });
  document.addEventListener("focusout", hideTip);
  document.addEventListener("keydown", ev => { if (ev.key === "Escape") { hideTip(); menu(false); } });
  // moving with Tab also scrolls the page: then the tooltip follows
  addEventListener("scroll", () => { if (tipOn) { if (tipOn === document.activeElement && tipOn.dataset.tip) showTip(tipOn, tipOn.dataset.tip); else hideTip(); } }, { passive: true });

  /* ---------- menu, chapters and top bar ---------- */

  function menu(on) {
    if (on === body.classList.contains("menu")) return;
    body.classList.toggle("menu", on);
    const b = page().querySelector(".burger");
    b.setAttribute("aria-expanded", on);
    page().querySelector(".body").inert = on;
    (on ? page().querySelector(".shut") : b).focus({ preventScroll: true });
  }
  all(".burger").forEach(b => b.addEventListener("click", () => menu(true)));
  all(".shut, .scrim").forEach(b => b.addEventListener("click", () => menu(false)));
  addEventListener("resize", () => { if (innerWidth > 760) menu(false); });

  /* The sidebar folds to icons by itself on medium screens. The button changes it: on a large screen the choice is kept,
     on a medium one it lasts until the size changes, so that a small window never opens with little room. */
  const size = () => innerWidth <= 760 ? "small" : innerWidth <= 1180 ? "medium" : "large";
  function fold(on) {
    root.classList.toggle("rail", on);
    all(".fold").forEach(b => { b.dataset.tip = on ? b.dataset.open : b.dataset.close; b.setAttribute("aria-label", b.dataset.tip); b.setAttribute("aria-expanded", !on); });
  }
  let was = size();
  fold(was === "medium" || (was === "large" && nav === "rail"));
  all(".fold").forEach(b => b.addEventListener("click", () => {
    const on = !root.classList.contains("rail");
    fold(on);
    if (size() === "large") { nav = on ? "rail" : "wide"; keep("eti-nav", nav); sync(true); }
    hideTip();
    layout(); setTimeout(layout, 260);  // again when the movement ends
  }));
  addEventListener("resize", () => { const s = size(); if (s !== was) { was = s; fold(s === "medium" || (s === "large" && nav === "rail")); } });

  let held = 0;
  function mark(key) {
    all(".nav[data-sec]", page()).forEach(a => {
      const on = a.dataset.sec === key;
      a.classList.toggle("on", on);
      if (on) a.setAttribute("aria-current", "location"); else a.removeAttribute("aria-current");
    });
  }
  function spy() {
    body.classList.toggle("stuck", scrollY > 8);
    if (Date.now() < held) return;
    const list = all(".chapter", page()), end = scrollY > 8 && innerHeight + scrollY >= root.scrollHeight - 4;
    const now = end ? list[list.length - 1] : list.filter(c => c.getBoundingClientRect().top <= innerHeight * .3).pop() || list[0];
    if (now) mark(now.dataset.sec);
  }
  let ticking = false;
  addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { ticking = false; spy(); }); } }, { passive: true });

  /** Opens whatever hides the target: a filter, a short list, a closed block, the short conversation. */
  function uncover(el) {
    for (let p = el; p && p !== body; p = p.parentElement) {
      if (p.matches("details")) p.open = true;
      if (p.classList.contains("fixes")) { const f = page().querySelector(".filters button"); if (el.hidden && f && p.contains(el)) f.click(); if (el.hidden && p.showAll) p.showAll(); }
      if (p.classList.contains("talk") && p.showAll) p.showAll();
    }
  }
  document.addEventListener("click", ev => {
    const a = ev.target.closest('a[href^="#"]');
    if (!a) return;
    const el = document.getElementById(a.getAttribute("href").slice(1));
    if (!el) return;
    ev.preventDefault();
    menu(false);
    uncover(el);
    if (a.matches(".nav")) { mark(a.dataset.sec); held = Date.now() + 1100; }
    if (a.matches(".nav, .brand a") && el.matches(".first")) scrollTo({ top: 0 }); else el.scrollIntoView({ block: "start" });
    if (a.matches(".skip")) el.focus({ preventScroll: true });
    if (el.matches(".fix, .turn")) {
      el.classList.remove("flash"); void el.offsetWidth; el.classList.add("flash");
      el.tabIndex = -1; el.focus({ preventScroll: true });
    }
  });

  /* ---------- share ---------- */

  const ready = window.ETIShare && typeof window.ETIShare.open === "function" && info.share;
  all(".share").forEach(b => {
    b.hidden = !ready;
    b.setAttribute("aria-label", b.textContent);
    b.addEventListener("click", () => {
      const s = info.share.kind === "progress" ? Object.assign({}, info.share, numbers()) : info.share;
      window.ETIShare.open(s, { lang: lang(), theme: root.dataset.theme });
    });
  });

  /* ---------- streak, totals and calendar: from the dates, at the moment of reading ---------- */

  // days as whole numbers, so the change to summer time does not matter
  const dayOf = iso => { const [y, m, d] = iso.split("-").map(Number); return Date.UTC(y, m - 1, d) / 864e5; };
  const today = () => { const n = new Date(); return Date.UTC(n.getFullYear(), n.getMonth(), n.getDate()) / 864e5; };
  const weekday = d => (d + 3) % 7;  // Monday is 0
  const dates = (info.dates || []).map(dayOf);
  function numbers() {
    const now = today(), t = new Date(now * 864e5), days = [...new Set(dates)].sort((a, b) => a - b), monday = now - weekday(now);
    let best = 0, run = 0;
    days.forEach((d, i) => { run = i && d - days[i - 1] === 1 ? run + 1 : 1; best = Math.max(best, run); });
    const alive = days.length && now - days[days.length - 1] <= 1, same = (d, month) => { const x = new Date(d * 864e5); return x.getUTCFullYear() === t.getUTCFullYear() && (!month || x.getUTCMonth() === t.getUTCMonth()); };
    return { streak: alive ? run : 0, bestStreak: best, week: dates.filter(d => d >= monday && d <= now).length, month: dates.filter(d => same(d, true)).length, year: dates.filter(d => same(d)).length };
  }
  function activity() {
    const n = numbers(), now = today(), did = new Set(dates), hour = new Date().getHours();
    all(".lang").forEach(R => {
      const t = T[R.dataset.lang], put = (k, v) => all('[data-act="' + k + '"]', R).forEach(x => { x.textContent = v; });
      const hello = R.querySelector(".hello");
      if (hello) hello.textContent = t[hour < 5 || hour >= 18 ? "evening" : hour < 12 ? "morning" : "afternoon"] + (hello.dataset.name ? ", " + hello.dataset.name : "");
      if (!R.querySelector(".streak")) return;
      put("streak", n.streak); put("best", n.bestStreak); put("week", n.week); put("month", n.month); put("year", n.year);
      R.querySelector("[data-act-word]").textContent = plural(t.run, n.streak);
      R.querySelector(".say").textContent = did.has(now) ? t.today : n.streak ? t.keep.replace("{n}", n.streak + 1) : t.back;
      all(".week li", R).forEach((li, i) => { const d = now - weekday(now) + i; li.className = (did.has(d) ? "done" : "") + (d === now ? " today" : ""); });
    });
  }
  function calendar() {
    const box = page().querySelector(".cal");
    if (!box || !box.clientWidth) return;
    const t = T[lang()], now = today(), weeks = Math.max(12, Math.min(53, Math.floor((box.clientWidth + 3) / 16)));
    if (box.dataset.weeks === weeks + "/" + now) return;
    box.dataset.weeks = weeks + "/" + now;
    box.textContent = "";
    const per = {}, start = now - weekday(now) - 7 * (weeks - 1);
    dates.forEach(d => { per[d] = (per[d] || 0) + 1; });
    const month = w => new Date((start + 7 * w) * 864e5).getUTCMonth(), next = [...Array(weeks).keys()].findIndex(w => month(w) !== month(0));
    for (let w = 0; w < weeks; w++) {
      const name = make("span", "m");
      // the first month is left out when the next name would touch it
      if (w ? month(w) !== month(w - 1) && w < weeks - 1 : next > 2) name.textContent = t.months[month(w)];
      box.append(name);
      for (let k = 0; k < 7; k++) {
        const d = start + 7 * w + k, n = per[d] || 0, x = new Date(d * 864e5), c = make("i", d > now ? "out" : (n ? "c" + Math.min(n, 3) : "") + (d === now ? " now" : ""));
        c.dataset.tip = (n ? plural(t.many, n) : t.none) + ", " + x.getUTCDate() + " " + t.months[x.getUTCMonth()] + " " + x.getUTCFullYear();
        box.append(c);
      }
    }
    box.style.maxWidth = weeks * 21 + "px";
    if (!box.nextElementSibling) {
      const key = make("div", "key");
      key.append(make("span", "", t.less), make("i"), make("i", "c1"), make("i", "c2"), make("i", "c3"), make("span", "", t.more));
      box.after(key);
    }
  }

  /* ---------- line charts: the pointer or the arrow keys pick the nearest point ---------- */

  all(".plot").forEach(p => {
    const dots = all(".dot", p), cross = p.querySelector(".cross"), area = p.querySelector(".area");
    let at = -1;
    const off = () => { dots.forEach(d => d.classList.remove("at")); cross.style.opacity = 0; at = -1; hideTip(); };
    const go = (i, speak) => {
      at = i;
      dots.forEach((d, n) => d.classList.toggle("at", n === i));
      cross.style.left = dots[i].style.left; cross.style.opacity = .6;
      const r = area.getBoundingClientRect(), d = dots[i];
      showTip(p, d.dataset.t, d.dataset.v, r.left + r.width * parseFloat(d.style.left) / 100, r.top + r.height * parseFloat(d.style.top) / 100);
      if (speak) live.textContent = d.dataset.v + ", " + d.dataset.t;
    };
    const near = ev => {
      const r = area.getBoundingClientRect(), x = 100 * (ev.clientX - r.left) / r.width;
      let b = 0;
      dots.forEach((d, i) => { if (Math.abs(parseFloat(d.style.left) - x) < Math.abs(parseFloat(dots[b].style.left) - x)) b = i; });
      if (b !== at || tipOn !== p) go(b);
    };
    p.addEventListener("pointermove", near); p.addEventListener("pointerdown", near);
    p.addEventListener("pointerleave", off); p.addEventListener("blur", off);
    p.addEventListener("focus", () => { if (p.matches(":focus-visible")) go(dots.length - 1, true); });
    p.addEventListener("keydown", ev => {
      const to = { ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: dots.length - 1 }[ev.key];
      if (to == null) return;
      ev.preventDefault();
      go(Math.max(0, Math.min(dots.length - 1, to)), true);
    });
  });

  /* ---------- long lists, filters and search ---------- */

  function more(after, text, act) {
    const b = make("button", "btn small more", text);
    b.type = "button";
    b.addEventListener("click", act);
    after.after(b);
    return b;
  }
  /** Shows the first items that pass the test, and a button for the rest. Returns update(test). */
  function limited(box, items, after, wordsFrom) {
    const max = +box.dataset.limit || 1e9, btn = more(after, "", () => box.showAll());
    let open = false, test = () => true;
    const draw = () => {
      let n = 0;
      items.forEach(x => { const ok = test(x); if (ok) n++; x.hidden = !ok || (!open && n > max); if (!x.hidden && x.matches(".rv") && n > 1) x.classList.add("in"); });
      btn.hidden = open || n <= max;
      btn.textContent = wordsFrom.all.replace("{n}", n);
      return n;
    };
    box.showAll = () => { open = true; const first = items.find(x => x.hidden && test(x)); draw(); if (first && document.activeElement === btn) { first.tabIndex = -1; first.focus({ preventScroll: true }); } };
    draw();
    return f => { test = f; return draw(); };
  }
  const flat = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

  all(".lang").forEach(R => safe(() => {
    const t = T[R.dataset.lang];
    all(".fixes", R).forEach(box => {
      const update = limited(box, all(".fix", box), box, t), buttons = box.previousElementSibling && box.previousElementSibling.matches(".filters") ? all("button", box.previousElementSibling) : [];
      buttons.forEach(b => b.addEventListener("click", () => {
        buttons.forEach(o => o.setAttribute("aria-pressed", o === b));
        update(x => b.dataset.k === "all" || x.dataset.kind === b.dataset.k);
      }));
    });

    const talk = R.querySelector(".talk"), turns = R.querySelector(".turns");
    if (talk && turns.children.length > 8) {
      talk.classList.add("short");
      const b = more(turns, t.talk, () => talk.showAll());
      talk.showAll = () => { talk.classList.remove("short"); b.hidden = true; };
    }

    const list = R.querySelector(".list tbody");
    if (list) {
      const rows = all("tr", list), update = limited(list, rows, R.querySelector(".list"), t), input = R.querySelector(".find input"), area = R.querySelector(".find select");
      if (input) {
        const text = new Map(rows.map(r => [r, flat(r.textContent)]));
        const run = () => {
          const want = flat(input.value).split(/\s+/).filter(Boolean);
          const n = update(r => want.every(w => text.get(r).includes(w)) && (!area.value || r.dataset.areas.split("|").includes(area.value)));
          R.querySelector(".nothing").hidden = n > 0;
          R.querySelector(".list").hidden = !n;
          R.querySelector(".found").textContent = plural(t.found, n);
        };
        input.addEventListener("input", run); area.addEventListener("change", run);
        run();
      }
    }

    /* the voice of the computer reads the word; only local voices, so nothing is sent anywhere */
    if ("speechSynthesis" in window && R.querySelector(".hear")) {
      const voice = () => speechSynthesis.getVoices().filter(v => v.localService && v.lang.replace("_", "-").startsWith("en")).sort((a, b) => b.lang.includes("US") - a.lang.includes("US"))[0];
      const show = () => { if (voice()) all(".hear", R).forEach(b => { b.hidden = false; }); };
      show(); speechSynthesis.addEventListener("voiceschanged", show);
      all(".hear", R).forEach(b => b.addEventListener("click", () => {
        speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(b.dataset.say);
        u.voice = voice(); u.lang = "en-US"; u.rate = .85;
        speechSynthesis.speak(u);
      }));
    }
  }));

  /* ---------- entrance: parts appear and numbers count when they come into view ---------- */

  function countUp(el) {
    const end = +el.dataset.count, text = el.textContent, dec = (String(end).split(".")[1] || "").length, loc = LOCALE[el.closest(".lang").dataset.lang], t0 = performance.now();
    if (!end) return;
    const step = now => {
      const k = Math.min(1, (now - t0) / 900), v = end * (1 - Math.pow(1 - k, 3));
      el.textContent = k < 1 ? v.toLocaleString(loc, { minimumFractionDigits: dec, maximumFractionDigits: dec }) : text;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  const still = !root.classList.contains("motion") || !("IntersectionObserver" in window);
  if (still) all(".rv").forEach(x => x.classList.add("in"));
  else {
    const eye = new IntersectionObserver(list => list.forEach(x => {
      if (!x.isIntersecting) return;
      eye.unobserve(x.target);
      x.target.classList.add("in");
      all("[data-count]", x.target).forEach(countUp);
    }), { rootMargin: "0px 0px -6% 0px" });
    all(".rv").forEach(x => eye.observe(x));
  }
  calm.addEventListener("change", () => { if (calm.matches) { root.classList.remove("motion"); all(".rv").forEach(x => x.classList.add("in")); } });
  addEventListener("beforeprint", () => { all(".rv").forEach(x => x.classList.add("in")); all("details").forEach(d => { d.open = true; }); all(".fixes, .talk, .list tbody").forEach(b => b.showAll && b.showAll()); });

  /* ---------- start ---------- */

  function layout() { safe(calendar); spy(); }
  safe(activity);
  setLang(root.dataset.first || "en");
  let wait;
  addEventListener("resize", () => { clearTimeout(wait); wait = setTimeout(layout, 120); });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) { safe(activity); layout(); } });
  if (location.hash) { const el = document.getElementById(location.hash.slice(1)); if (el) { uncover(el); el.scrollIntoView({ behavior: "instant" }); } }
  window.ETIApp = true;
})();
