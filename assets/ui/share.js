/* Share dialog: draws an image of one interview or of the progress, and helps to post it.
   Use: ETIShare.open(payload, {lang: "en" | "pt" | "es", theme: "light" | "dark"}).
   Nothing leaves the computer until the user posts. No dependencies. */
(function () {
  "use strict";

  /* ---------- texts ---------- */

  const T = {
    en: {
      dialogProgress: "Share my progress", dialogInterview: "Share this interview", close: "Close",
      format: "Format", square: "Square", landscape: "Wide", story: "Story",
      squareTip: "1080 × 1080, for LinkedIn and Instagram", landscapeTip: "1200 × 627, for LinkedIn and X", storyTip: "1080 × 1920, for stories and status",
      style: "Style", dark: "Dark", light: "Light", vivid: "Vivid",
      imageLang: "Image language", show: "Show", name: "My name", tech: "Technical score",
      copy: "Copy image", copying: "Copying…", copiedBtn: "Copied", download: "Download PNG", share: "Share…",
      copied: "Copied. Paste it in your post with {key}.", copiedTouch: "Copied. Now paste it in your post.",
      refused: "The browser did not allow the copy. Right-click the image and choose “Copy image”, or download it.",
      refusedTouch: "The browser did not allow the copy. Press and hold the image to copy it, or download it.",
      downloaded: "The image is in your downloads folder.", failed: "The image could not be created. Try another format.",
      shareFailed: "Sharing did not work here. Copy or download the image instead.",
      post: "Post text", copyText: "Copy text", textCopied: "Text copied.", textRefused: "The text is selected. Copy it with {key}.",
      reset: "Restore suggestion", tooLong: "{n} characters. X accepts 280 on a free account.",
      publish: "Post on", hint: "One click copies the image and opens the site with your text. There, paste the image with {key}.",
      hintTouch: "One tap copies the image and opens the site with your text. There, paste the image into the post.",
      insta: "Instagram takes a file instead: one click downloads the image, copies the text and opens the site. For Facebook, copy the image.",
      instaTab: "downloads the image, copies the text and opens a new tab",
      instaOpened: "Image downloaded and text copied. On Instagram, click Create (+), choose the image from your downloads folder and paste the text with {key} in the caption.",
      instaBlocked: "Image downloaded and text copied, but the browser blocked the new tab.",
      instaNoText: "Image downloaded. The browser did not allow copying the text: use “Copy text”, then on Instagram click Create (+) and choose the image.",
      opened: "Image copied and {net} opened. Paste the image there with {key}.", openedTouch: "Image copied and {net} opened. Paste the image there.",
      blocked: "Image copied, but the browser blocked the new tab.", openNet: "Open {net}",
      newTab: "copies the image and opens a new tab", preview: "Preview",
      altProgress: "Image with my progress. Spoken English level: {level}.", altInterview: "Image of the interview “{title}”. Spoken English level: {level}."
    },
    pt: {
      dialogProgress: "Compartilhar meu progresso", dialogInterview: "Compartilhar esta entrevista", close: "Fechar",
      format: "Formato", square: "Quadrado", landscape: "Horizontal", story: "Story",
      squareTip: "1080 × 1080, para LinkedIn e Instagram", landscapeTip: "1200 × 627, para LinkedIn e X", storyTip: "1080 × 1920, para stories e status",
      style: "Estilo", dark: "Escuro", light: "Claro", vivid: "Vibrante",
      imageLang: "Idioma da imagem", show: "Mostrar", name: "Meu nome", tech: "Nota técnica",
      copy: "Copiar imagem", copying: "Copiando…", copiedBtn: "Copiada", download: "Baixar PNG", share: "Compartilhar…",
      copied: "Imagem copiada. Cole na sua postagem com {key}.", copiedTouch: "Imagem copiada. Agora cole na sua postagem.",
      refused: "O navegador não permitiu copiar. Clique com o botão direito na imagem e escolha “Copiar imagem”, ou baixe o arquivo.",
      refusedTouch: "O navegador não permitiu copiar. Toque e segure a imagem para copiar, ou baixe o arquivo.",
      downloaded: "A imagem está na sua pasta de downloads.", failed: "Não foi possível criar a imagem. Tente outro formato.",
      shareFailed: "Não deu para compartilhar por aqui. Copie ou baixe a imagem.",
      post: "Texto da postagem", copyText: "Copiar texto", textCopied: "Texto copiado.", textRefused: "O texto está selecionado. Copie com {key}.",
      reset: "Voltar à sugestão", tooLong: "{n} caracteres. O X aceita 280 na conta gratuita.",
      publish: "Postar no", hint: "Um clique copia a imagem e abre o site com o seu texto. Lá, cole a imagem com {key}.",
      hintTouch: "Um toque copia a imagem e abre o site com o seu texto. Lá, cole a imagem na postagem.",
      insta: "O Instagram pede um arquivo: um clique baixa a imagem, copia o texto e abre o site. Para o Facebook, copie a imagem.",
      instaTab: "baixa a imagem, copia o texto e abre uma nova aba",
      instaOpened: "Imagem baixada e texto copiado. No Instagram, clique em Criar (+), escolha a imagem na pasta de downloads e cole o texto na legenda com {key}.",
      instaBlocked: "Imagem baixada e texto copiado, mas o navegador bloqueou a nova aba.",
      instaNoText: "Imagem baixada. O navegador não permitiu copiar o texto: use “Copiar texto” e, no Instagram, clique em Criar (+) e escolha a imagem.",
      opened: "Imagem copiada e {net} aberto. Cole a imagem lá com {key}.", openedTouch: "Imagem copiada e {net} aberto. Cole a imagem lá.",
      blocked: "Imagem copiada, mas o navegador bloqueou a nova aba.", openNet: "Abrir {net}",
      newTab: "copia a imagem e abre uma nova aba", preview: "Prévia",
      altProgress: "Imagem com o meu progresso. Nível do inglês falado: {level}.", altInterview: "Imagem da entrevista “{title}”. Nível do inglês falado: {level}."
    },
    es: {
      dialogProgress: "Compartir mi progreso", dialogInterview: "Compartir esta entrevista", close: "Cerrar",
      format: "Formato", square: "Cuadrado", landscape: "Horizontal", story: "Story",
      squareTip: "1080 × 1080, para LinkedIn e Instagram", landscapeTip: "1200 × 627, para LinkedIn y X", storyTip: "1080 × 1920, para stories y estados",
      style: "Estilo", dark: "Oscuro", light: "Claro", vivid: "Vivo",
      imageLang: "Idioma de la imagen", show: "Mostrar", name: "Mi nombre", tech: "Nota técnica",
      copy: "Copiar imagen", copying: "Copiando…", copiedBtn: "Copiada", download: "Descargar PNG", share: "Compartir…",
      copied: "Imagen copiada. Pégala en tu publicación con {key}.", copiedTouch: "Imagen copiada. Ahora pégala en tu publicación.",
      refused: "El navegador no permitió copiar. Haz clic derecho en la imagen y elige “Copiar imagen”, o descárgala.",
      refusedTouch: "El navegador no permitió copiar. Mantén pulsada la imagen para copiarla, o descárgala.",
      downloaded: "La imagen está en tu carpeta de descargas.", failed: "No se pudo crear la imagen. Prueba con otro formato.",
      shareFailed: "No se pudo compartir desde aquí. Copia o descarga la imagen.",
      post: "Texto de la publicación", copyText: "Copiar texto", textCopied: "Texto copiado.", textRefused: "El texto está seleccionado. Cópialo con {key}.",
      reset: "Volver a la sugerencia", tooLong: "{n} caracteres. X acepta 280 en la cuenta gratuita.",
      publish: "Publicar en", hint: "Un clic copia la imagen y abre el sitio con tu texto. Allí, pega la imagen con {key}.",
      hintTouch: "Un toque copia la imagen y abre el sitio con tu texto. Allí, pega la imagen en la publicación.",
      insta: "Instagram pide un archivo: un clic descarga la imagen, copia el texto y abre el sitio. Para Facebook, copia la imagen.",
      instaTab: "descarga la imagen, copia el texto y abre una pestaña nueva",
      instaOpened: "Imagen descargada y texto copiado. En Instagram, haz clic en Crear (+), elige la imagen en tu carpeta de descargas y pega el texto en el pie de foto con {key}.",
      instaBlocked: "Imagen descargada y texto copiado, pero el navegador bloqueó la pestaña nueva.",
      instaNoText: "Imagen descargada. El navegador no permitió copiar el texto: usa “Copiar texto” y, en Instagram, haz clic en Crear (+) y elige la imagen.",
      opened: "Imagen copiada y {net} abierto. Pega la imagen allí con {key}.", openedTouch: "Imagen copiada y {net} abierto. Pega la imagen allí.",
      blocked: "Imagen copiada, pero el navegador bloqueó la pestaña nueva.", openNet: "Abrir {net}",
      newTab: "copia la imagen y abre una pestaña nueva", preview: "Vista previa",
      altProgress: "Imagen con mi progreso. Nivel de inglés hablado: {level}.", altInterview: "Imagen de la entrevista “{title}”. Nivel de inglés hablado: {level}."
    }
  };

  /* Texts drawn on the image. */
  const I = {
    en: {
      locale: "en-US", kickerInterview: "Mock tech interview in English", kickerProgress: "Mock interviews with AI",
      titleProgress: "My English for tech interviews", titleInterview: "Tech interview practice", levelCaption: "Spoken English level",
      range: "Range", accuracy: "Accuracy", fluency: "Fluency", interaction: "Interaction", coherence: "Coherence",
      aspects: "Five aspects", areas: "What we talked about", line: "Level over time", first: "First interview", more: "and {n} more",
      minutes: ["minute", "minutes"], words: ["word spoken", "words spoken"], clarity: "speech clarity", tech: "technical score",
      interviews: ["interview", "interviews"], streak: ["day in a row", "days in a row"], best: "best streak", days: " days", month: "this month",
      note: "AI estimate, not a certificate"
    },
    pt: {
      locale: "pt-BR", kickerInterview: "Simulação de entrevista técnica em inglês", kickerProgress: "Simulações de entrevista com IA",
      titleProgress: "Meu inglês para entrevistas de tecnologia", titleInterview: "Treino de entrevista técnica", levelCaption: "Nível do inglês falado",
      range: "Repertório", accuracy: "Precisão", fluency: "Fluência", interaction: "Interação", coherence: "Coerência",
      aspects: "Cinco aspectos", areas: "Sobre o que falamos", line: "Evolução do nível", first: "Primeira entrevista", more: "e mais {n}",
      minutes: ["minuto", "minutos"], words: ["palavra falada", "palavras faladas"], clarity: "clareza da fala", tech: "nota técnica",
      interviews: ["entrevista", "entrevistas"], streak: ["dia seguido", "dias seguidos"], best: "melhor sequência", days: " dias", month: "neste mês",
      note: "Estimativa de IA, não é um certificado"
    },
    es: {
      locale: "es-AR", kickerInterview: "Simulacro de entrevista técnica en inglés", kickerProgress: "Simulacros de entrevista con IA",
      titleProgress: "Mi inglés para entrevistas de tecnología", titleInterview: "Práctica de entrevista técnica", levelCaption: "Nivel de inglés hablado",
      range: "Repertorio", accuracy: "Corrección", fluency: "Fluidez", interaction: "Interacción", coherence: "Coherencia",
      aspects: "Cinco aspectos", areas: "De qué hablamos", line: "Evolución del nivel", first: "Primera entrevista", more: "y {n} más",
      minutes: ["minuto", "minutos"], words: ["palabra dicha", "palabras dichas"], clarity: "claridad al hablar", tech: "nota técnica",
      interviews: ["entrevista", "entrevistas"], streak: ["día seguido", "días seguidos"], best: "mejor racha", days: " días", month: "este mes",
      note: "Estimación de IA, no es un certificado"
    }
  };

  /* ---------- data helpers ---------- */

  const LEVELS = [["A1", 1], ["A2", 2], ["A2+", 2.5], ["B1", 3], ["B1+", 3.5], ["B2", 4], ["B2+", 4.5], ["C1", 5], ["C2", 6]];
  const BASE = ["A1", "A2", "B1", "B2", "C1", "C2"];
  const ASPECTS = ["range", "accuracy", "fluency", "interaction", "coherence"];
  const isNum = (v) => typeof v === "number" && isFinite(v);
  const levelValue = (label) => { const f = LEVELS.find((l) => l[0] === label); return f ? f[1] : 0; };
  /* Same rule as the pages: the highest level reached, with a small tolerance for averages. */
  const levelName = (v) => LEVELS.reduce((r, l) => (l[1] <= v + 0.2 ? l[0] : r), "A1");
  const fill = (s, o) => s.replace(/\{(\w+)\}/g, (m, k) => (k in o ? o[k] : m));
  const pick = (v, lang) => (v && typeof v === "object" ? v[lang] || v.en || v.pt : v) || "";
  const plural = (pair, n) => pair[n === 1 ? 0 : 1];

  function dateText(iso, lang, short) {
    const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(iso || "");
    if (!m) return "";
    const d = new Date(+m[1], m[2] - 1, +m[3], 12);
    if (short) return new Intl.DateTimeFormat(I[lang].locale, { day: "numeric", month: "short" }).format(d).replace(/\./g, "");
    return new Intl.DateTimeFormat(I[lang].locale, { day: "numeric", month: "long", year: "numeric" }).format(d);
  }

  function numbers(p, o) {
    const t = I[o.lang], out = [];
    const n = (v, digits) => v.toLocaleString(t.locale, { maximumFractionDigits: digits || 0 });
    const add = (v, label, digits, unit) => out.push({ value: n(v, digits), unit: unit || "", label });
    if (p.kind === "progress") {
      if (isNum(p.interviews)) add(p.interviews, plural(t.interviews, p.interviews));
      if (p.streak > 1) add(p.streak, plural(t.streak, p.streak));
      else if (p.bestStreak > 1) add(p.bestStreak, t.best, 0, t.days);
      else if (p.month > 0 && p.month !== p.interviews) add(p.month, t.month);
    } else if (isNum(p.minutes) && p.minutes >= 1) add(p.minutes, plural(t.minutes, Math.round(p.minutes)));
    if (p.kind !== "progress" && isNum(p.words)) add(p.words, plural(t.words, p.words));
    if (isNum(p.clarity)) add(p.clarity, t.clarity, 0, "%");
    if (isNum(p.tech) && o.showTech) add(p.tech, t.tech, 1, "/10");
    if (p.kind === "progress" && isNum(p.words)) add(p.words, plural(t.words, p.words));
    return out.slice(0, 4);
  }

  const LINK = "bit.ly/english-tech-interview";

  function suggestion(p, lang) {
    const now = levelValue(p.level), next = BASE.find((b) => levelValue(b) > now);
    const mins = isNum(p.minutes) && p.minutes >= 2 ? Math.round(p.minutes) : 0;
    const title = pick(p.title, lang), n = p.interviews || 0, week = p.week || 0;
    const from = p.levels && p.levels.length > 1 ? p.levels[0].value : now;
    const rose = levelValue(p.level) - from >= 0.5;
    const s = [];
    if (lang === "pt") {
      if (p.kind === "interview") {
        s.push("Fiz uma simulação de entrevista técnica em inglês" + (title ? " “" + title + "”." : "."));
        if (p.level) s.push((mins ? "Foram " + mins + " minutos de conversa, e meu inglês falado" : "Meu inglês falado") + " ficou em " + p.level + ".");
      } else {
        s.push("Estou treinando entrevistas técnicas em inglês com IA.");
        if (n > 1) s.push("Já foram " + n + (week > 1 && week < n ? ", " + week + " delas nesta semana." : "."));
        if (p.level) s.push(rose ? "Comecei no " + levelName(from) + " e hoje estou perto do " + p.level + "." : "Hoje meu inglês falado está perto do " + p.level + ".");
      }
      if (next && p.level) s.push("Próximo passo: " + next + ".");
      return s.join(" ") + "\n\nComo você treina para entrevistas em inglês?\n\nDisponível em " + LINK;
    }
    if (lang === "es") {
      if (p.kind === "interview") {
        s.push("Hice un simulacro de entrevista técnica en inglés" + (title ? " “" + title + "”." : "."));
        if (p.level) s.push((mins ? "Fueron " + mins + " minutos de conversación, y mi inglés hablado" : "Mi inglés hablado") + " quedó en " + p.level + ".");
      } else {
        s.push("Estoy entrenando entrevistas técnicas en inglés con IA.");
        if (n > 1) s.push("Ya van " + n + (week > 1 && week < n ? ", " + week + " de ellas esta semana." : "."));
        if (p.level) s.push(rose ? "Empecé en " + levelName(from) + " y hoy estoy cerca de " + p.level + "." : "Hoy mi inglés hablado está cerca de " + p.level + ".");
      }
      if (next && p.level) s.push("Próximo paso: " + next + ".");
      return s.join(" ") + "\n\n¿Cómo entrenas para entrevistas en inglés?\n\nDisponible en " + LINK;
    }
    if (p.kind === "interview") {
      s.push("I did a mock tech interview in English" + (title ? " “" + title + "”." : "."));
      if (p.level) s.push((mins ? "We talked for " + mins + " minutes, and my spoken English" : "My spoken English") + " came out at " + p.level + ".");
    } else {
      s.push("I’m practising tech interviews in English with AI.");
      if (n > 1) s.push(n + " so far" + (week > 1 && week < n ? ", " + week + " of them this week." : "."));
      if (p.level) s.push(rose ? "I started at " + levelName(from) + " and I’m now around " + p.level + "." : "My spoken English is around " + p.level + " now.");
    }
    if (next && p.level) s.push("Next step: " + next + ".");
    return s.join(" ") + "\n\nHow do you train for interviews in English?\n\nAvailable at " + LINK;
  }

  /* ---------- drawing ---------- */

  const FONT = '"Segoe UI", system-ui, -apple-system, "Helvetica Neue", Roboto, Arial, sans-serif';
  const SIZES = { square: [1080, 1080], landscape: [1200, 627], story: [1080, 1920] };
  /* on: current step, past: steps already climbed, off: steps ahead */
  const STYLES = {
    dark: { bg: "#0e1626", ink: "#f4f7fc", mute: "#a3b1c9", line: "#2a3852", on: "#5ea8ff", onInk: "#08182f", past: "#254a7c", pastInk: "#dbe9fd", off: "#1a263c", offInk: "#8c9bb6", bar: "#5ea8ff", tech: "#ffac5f" },
    light: { bg: "#f5f8fc", ink: "#101c33", mute: "#54627b", line: "#d3dce9", on: "#1c62d6", onInk: "#ffffff", past: "#a9c8f5", pastInk: "#123a7c", off: "#e4eaf3", offInk: "#61708a", bar: "#1c62d6", tech: "#b9500a" },
    vivid: { bg: "#2436d9", ink: "#ffffff", mute: "#ced5ff", line: "#5565ee", on: "#ffd53d", onInk: "#1b2163", past: "#7f8cf8", pastInk: "#0f1550", off: "#3547e4", offInk: "#ced5ff", bar: "#ffd53d", tech: "#ffd53d" }
  };

  function render(p, o) {
    const [W, H] = SIZES[o.format], c = STYLES[o.style], t = I[o.lang];
    const canvas = document.createElement("canvas");
    canvas.width = W; canvas.height = H;
    const g = canvas.getContext("2d");
    const font = (size, weight) => { g.font = (weight || 400) + " " + size + "px " + FONT; };
    const width = (s) => g.measureText(s).width;
    const CAP = 0.71; // height of a capital letter, as a part of the font size

    function cut(s, max) {
      if (width(s) <= max) return s;
      const a = Array.from(s);
      while (a.length && width(a.join("").trimEnd() + "…") > max) a.pop();
      return a.join("").trimEnd() + "…";
    }
    function text(s, x, y, color, align) {
      g.fillStyle = color; g.textAlign = align || "left"; g.textBaseline = "alphabetic"; g.fillText(s, x, y);
    }
    /* One line that shrinks, and only then is cut. Returns the size used. */
    function one(s, x, y, max, size, min, weight, color, align) {
      font(size, weight);
      while (size > min && width(s) > max) font(--size, weight);
      text(cut(s, max), x, y, color, align);
      return size;
    }
    function wrap(s, max) {
      const lines = []; let line = "";
      for (let word of s.split(/\s+/).filter(Boolean)) {
        if (line && width(line + " " + word) <= max) { line += " " + word; continue; }
        if (line) lines.push(line);
        while (width(word) > max) { // one very long word
          let k = word.length; while (k > 1 && width(word.slice(0, k)) > max) k--;
          lines.push(word.slice(0, k)); word = word.slice(k);
        }
        line = word;
      }
      if (line) lines.push(line);
      return lines;
    }
    function box(x, y, w, h, r, color) {
      if (w <= 0 || h <= 0) return;
      r = Math.min(r, w / 2, h / 2);
      g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
      g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); g.fillStyle = color; g.fill();
    }

    /* Name, kind, date. Returns the y where it ends. */
    function header(x, y, w, s) {
      const name = o.showName && p.name ? p.name.trim() : "", kind = p.kind === "progress" ? t.kickerProgress : t.kickerInterview;
      const date = dateText(p.date, o.lang);
      font(s); const dw = date ? width(date) + s : 0;
      const base = y + s * (name ? 0.95 : 0.8);
      if (date) text(date, x + w, base, c.mute, "right");
      if (!name) { one(kind, x, base, w - dw, s, s * 0.75, 400, c.mute); return y + s; }
      one(name, x, base, w - dw, Math.round(s * 1.25), s * 0.8, 700, c.ink);
      one(kind, x, y + s * 2.3, w, s, s * 0.75, 400, c.mute);
      return y + s * 2.5;
    }
    function title(x, y, w, max, min, maxLines) {
      const s = p.kind === "progress" ? t.titleProgress : pick(p.title, o.lang) || t.titleInterview;
      let size = max, lines;
      for (;; size -= 2) { font(size, 700); lines = wrap(s, w); if (lines.length <= maxLines || size <= min) break; }
      if (lines.length > 1 && lines.length <= maxLines) { // even lines, no lonely word at the end
        for (let k = w - 8; k > w * 0.5; k -= 8) { const next = wrap(s, k); if (next.length > lines.length || next.some((l) => width(l) > k)) break; lines = next; }
      }
      if (lines.length > maxLines) { lines = lines.slice(0, maxLines); lines[maxLines - 1] = cut(lines[maxLines - 1] + " …", w).replace(/ …$/, "…"); }
      lines.forEach((l, i) => text(l, x, y + size * (0.8 + i * 1.16), c.ink));
      return y + size * (0.98 + (lines.length - 1) * 1.16);
    }

    /* The picture of the card: six steps, with the level standing on the low ones. */
    function stairs(x, y, w, h, small) {
      const v = levelValue(p.level), gap = Math.round(w * 0.012), sw = (w - gap * 5) / 6, low = h * 0.17;
      const top = (i) => low + (h - low) * Math.pow(i / 5, 1.4), now = Math.floor(v) - 1;
      const ls = Math.max(small, Math.min(sw * 0.26, small * 1.35));
      for (let i = 0; i < 6; i++) {
        const sx = x + i * (sw + gap), sh = top(i), sy = y + h - sh, state = i === now ? "on" : i < now ? "past" : "off";
        box(sx, sy, sw, sh, small * 0.4, c[state]);
        if (v % 1 && i === now + 1) { // the plus: half way to the next step
          g.save(); g.beginPath(); g.rect(sx, y + h - sh / 2, sw, sh / 2); g.clip(); box(sx, sy, sw, sh, small * 0.4, c.past); g.restore();
        }
        font(ls, i === now ? 800 : 600);
        text(BASE[i], sx + sw / 2, y + h - low / 2 + ls * CAP / 2, v % 1 && i === now + 1 ? c.pastInk : c[state + "Ink"], "center");
      }
      const cs = one(t.levelCaption, x, y + small * 0.8, sw * 3.6, small, small * 0.7, 400, c.mute);
      const label = p.level || "–", from = y + cs * 1.65;
      for (let size = Math.round(h * 0.9); size > 20; size -= 2) {
        font(size, 800);
        const lw = width(label), last = Math.min(5, Math.floor((lw + small * 0.5) / (sw + gap)));
        const floor = y + h - top(last) - small * 0.75;
        if (from + size * CAP <= floor) { text(label, x + g.measureText(label).actualBoundingBoxLeft, floor, c.ink); break; }
      }
    }

    function aspects(x, y, w, h, s) {
      const list = ASPECTS.filter((k) => p.aspects && isNum(p.aspects[k])), row = h / ASPECTS.length;
      font(s); const lw = Math.max(...ASPECTS.map((k) => width(t[k]))) + s * 0.8;
      font(s, 700); const vw = width("B2+") + s * 0.6, bw = w - lw - vw, bh = Math.max(8, Math.round(s * 0.46));
      list.forEach((k, i) => {
        const mid = y + row * (i + 0.5), v = Math.max(0, Math.min(6, p.aspects[k])), base = mid + s * CAP / 2;
        font(s); text(t[k], x, base, c.ink);
        box(x + lw, mid - bh / 2, bw, bh, bh / 2, c.off);
        box(x + lw, mid - bh / 2, Math.max(bh, bw * v / 6), bh, bh / 2, c.bar);
        font(s, 700); text(levelName(v), x + w, base, c.ink, "right");
      });
    }

    function heading(s, x, y, w, size) { one(s, x, y + size * 0.8, w, size, size * 0.7, 400, c.mute); return y + size * 1.55; }

    function areaList(x, y, w, h, s) {
      const all = areas; let size = s, items, shown = all.length;
      const lay = () => { font(size, 600); return all.slice(0, shown).map((a) => wrap(a, w - size)); };
      const tall = (it) => it.reduce((n, l) => n + l.length * size * 1.22 + size * 0.42, shown < all.length ? size * 1.2 : -size * 0.42);
      for (;;) {
        items = lay();
        if (tall(items) <= h) break;
        if (size > s * 0.8) { size -= 1; continue; }
        if (shown > 1) { shown--; size = s; continue; }
        items = [[cut(all[0], w - size)]]; break;
      }
      items.forEach((lines) => {
        box(x, y + size * 0.42, size * 0.42, size * 0.42, size * 0.1, c.bar);
        lines.forEach((l) => { text(l, x + size, y + size * 0.9, c.ink); y += size * 1.22; });
        y += size * 0.42;
      });
      if (shown < all.length) { font(size); text(fill(t.more, { n: all.length - shown }), x + size, y + size * 0.9, c.mute); }
    }

    function levelLine(x, y, w, h, s) {
      const pts = levels, vals = pts.map((l) => l.value), foot = s * 1.5;
      let lo = Math.floor(Math.min(...vals)), hi = Math.ceil(Math.max(...vals));
      if (hi - lo < 2) { if (lo > 1) lo--; if (hi - lo < 2 && hi < 6) hi++; }
      if (hi - lo < 1) lo = hi - 1;
      font(s, 600);
      const x0 = x + width("B2") + s * 0.8, x1 = x + w - s * 0.6, y0 = y + s * 0.5, y1 = y + h - foot - s * 0.2;
      const py = (v) => y1 - (y1 - y0) * (v - lo) / (hi - lo);
      for (let v = lo; v <= hi; v++) {
        g.fillStyle = c.line; g.fillRect(x0, Math.round(py(v)) - 1, x + w - x0, 2);
        if (v === lo || v === hi || (y1 - y0) / (hi - lo) > s * 1.15) text(BASE[v - 1], x, py(v) + s * CAP / 2, c.mute);
      }
      const n = pts.length, px = (i) => (n === 1 ? (x0 + x1) / 2 : x0 + s * 0.6 + (x1 - x0 - s * 0.6) * i / (n - 1));
      const lw = Math.max(4, s * 0.2), dot = (i, r, color) => { g.beginPath(); g.arc(px(i), py(vals[i]), r, 0, 7); g.fillStyle = color; g.fill(); };
      g.beginPath(); vals.forEach((v, i) => (i ? g.lineTo(px(i), py(v)) : g.moveTo(px(i), py(v))));
      g.strokeStyle = c.bar; g.lineWidth = lw; g.lineJoin = g.lineCap = "round"; if (n > 1) g.stroke();
      if (n <= 14) vals.forEach((v, i) => dot(i, lw * 1.25, c.bar));
      dot(n - 1, lw * 2.6, c.bg); dot(n - 1, lw * 1.9, c.on);
      font(s * 0.9);
      const base = y + h - s * 0.2, a = dateText(pts[0].date, o.lang, true), b = dateText(pts[n - 1].date, o.lang, true);
      if (n === 1) { one(t.first, (x0 + x + w) / 2, base, x + w - x0, s * 0.9, s * 0.6, 400, c.mute, "center"); return; }
      text(a, x0, base, c.mute); if (b !== a) text(b, x + w, base, c.mute, "right");
    }

    function stats(x, y, w, h, s, cols) {
      const list = numbers(p, o); if (!list.length) return;
      const n = Math.min(cols, list.length), gap = s * 1.3, cw = (w - gap * (n - 1)) / n, rh = h / Math.ceil(list.length / cols);
      list.forEach((m, i) => {
        const sx = x + (i % n) * (cw + gap), sy = y + Math.floor(i / n) * rh;
        let size = Math.min(s * 2.3, rh * 0.62), vw, uw;
        for (; size > 16; size--) { font(size, 700); vw = width(m.value); font(size * 0.5, 600); uw = m.unit ? width(m.unit) + size * 0.06 : 0; if (vw + uw <= cw) break; }
        const base = sy + s * 2.3 * CAP;
        font(size, 700); text(m.value, sx, base, m.label === t.tech ? c.tech : c.ink);
        if (m.unit) { font(size * 0.5, 600); text(m.unit, sx + vw + size * 0.06, base, c.mute); }
        one(m.label, sx, base + s * 1.35, cw, s, s * 0.7, 400, c.mute);
      });
    }
    function footer(x, y, w, s) {
      font(s, 700); const bw = width(LINK); text(LINK, x, y, c.ink);
      one(t.note, x + w, y, w - bw - s, Math.round(s * 0.8), s * 0.6, 400, c.mute, "right");
    }
    const rule = (x, y, w) => { g.fillStyle = c.line; g.fillRect(x, Math.round(y), w, 2); };

    const areas = p.kind === "interview" ? (pick(p.areas, o.lang) || []).filter(Boolean) : [];
    const levels = p.kind === "progress" ? (p.levels || []).filter((l) => l && isNum(l.value)) : [];
    const sideTitle = areas.length ? t.areas : levels.length ? t.line : "";
    const side = (x, y, w, h, s) => { const y2 = heading(sideTitle, x, y, w, s); (areas.length ? areaList : levelLine)(x, y2, w, y + h - y2, s); };
    const block = (x, y, w, h, s) => { const y2 = heading(t.aspects, x, y, w, s); aspects(x, y2, w, y + h - y2, s); };
    const hasStats = numbers(p, o).length > 0;

    g.fillStyle = c.bg; g.fillRect(0, 0, W, H);

    if (o.format === "landscape") {
      const m = 56, w = W - m * 2, s = 21;
      footer(m, H - 40, w, 20);
      const sy = H - 172; if (hasStats) { rule(m, sy, w); stats(m, sy + 22, w, 84, 21, 4); }
      const y = title(m, header(m, 42, w, 22) + 12, w, 40, 30, p.kind === "progress" ? 1 : 2) + 24, h = (hasStats ? sy - 26 : H - 96) - y;
      if (sideTitle) { stairs(m, y, 420, h, s); block(m + 460, y, 320, h, s); side(m + 820, y, w - 820, h, s); }
      else { stairs(m, y, 540, h, s); block(m + 600, y, w - 600, h, s); }
    } else if (o.format === "story") {
      // The top and the bottom stay free: the apps put their own controls there.
      const m = 84, w = W - m * 2, s = 34, end = H - 190;
      footer(m, end, w, 25);
      let y = title(m, header(m, 160, w, 34) + 34, w, 74, 50, p.kind === "progress" ? 2 : 4) + 56;
      const sh = 135, sy = hasStats ? end - 80 - sh : end - 60;
      if (hasStats) { rule(m, sy - 36, w); stats(m, sy, w, sh, 30, 4); }
      const free = (hasStats ? sy - 36 - 44 : sy) - y, gap = 52, body = free - gap * (sideTitle ? 2 : 1);
      const hs = body * (sideTitle ? 0.4 : 0.6), ha = body * (sideTitle ? 0.33 : 0.4);
      stairs(m, y, w, hs, s); y += hs + gap;
      block(m, y, w, ha, s); y += ha + gap;
      if (sideTitle) side(m, y, w, body - hs - ha, s);
    } else {
      const m = 72, w = W - m * 2, s = 27;
      footer(m, H - 56, w, 25);
      const sy = H - 222; if (hasStats) { rule(m, sy, w); stats(m, sy + 28, w, 100, 26, 4); }
      const y = title(m, header(m, 62, w, 28) + 22, w, 57, 40, 3) + 34, h = (hasStats ? sy - 34 : H - 130) - y, hb = Math.min(258, h * 0.46), hs = h - hb - 40;
      stairs(m, y, w, hs, s);
      if (sideTitle) { block(m, y + hs + 40, 470, hb, s); side(m + 530, y + hs + 40, w - 530, hb, s); }
      else block(m, y + hs + 40, w, hb, s);
    }
    return canvas;
  }

  /* ---------- dialog ---------- */

  const svg = (d, solid) => '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false" ' +
    (solid ? 'fill="currentColor"' : 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"') + ">" + d + "</svg>";
  const ICON = {
    close: svg('<path d="M6 6l12 12M18 6L6 18"/>'),
    copy: svg('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4V5a1 1 0 0 1 1-1h10v1"/>'),
    check: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>'),
    download: svg('<path d="M12 4v11M7.5 11L12 15.5 16.5 11M5 20h14"/>'),
    share: svg('<path d="M12 15V4M8 7.5L12 3.5l4 4M6 11v8a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1v-8"/>'),
    linkedin: svg('<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.129 2.062 2.062 0 0 1 0 4.129zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>', true),
    x: svg('<path d="M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"/>', true),
    instagram: svg('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.3" cy="6.7" r=".6" fill="currentColor"/>'),
    whatsapp: svg('<path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/>', true)
  };
  /* Only sites that open a composer with a text given in the address. None of them accepts an image that way. */
  const NETS = [
    ["linkedin", "LinkedIn", "https://www.linkedin.com/feed/?shareActive=true&text="],
    ["x", "X", "https://x.com/intent/post?text="],
    ["whatsapp", "WhatsApp", "https://wa.me/?text="],
    ["instagram", "Instagram", ""] // no address opens its composer: see doInstagram
  ];
  const KEY = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent) ? "Cmd+V" : "Ctrl+V";
  const COPYKEY = KEY.replace("V", "C");
  const touch = () => !!(window.matchMedia && matchMedia("(hover: none) and (pointer: coarse)").matches);
  const esc = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));

  const kept = {}; // choices kept while the page is open
  let current = null;

  function open(payload, opts) {
    if (current) current.close();
    opts = opts || {};
    const lang = T[opts.lang] ? opts.lang : "en", theme = opts.theme === "dark" ? "dark" : "light", t = T[lang], back = document.activeElement;
    const o = { format: kept.format || "square", style: kept.style || theme, lang, showName: kept.showName !== false, showTech: kept.showTech !== false };
    const p = payload, isProgress = p.kind === "progress";
    let blob = null, blobJob = null, turn = 0, url = "", edited = false, noteTimer = 0;

    const radios = (key, label, items) => '<fieldset class="eti-field"><legend>' + label + '</legend><div class="eti-seg">' + items.map(([v, name, tip, mark]) =>
      '<label' + (tip ? ' title="' + tip + '"' : "") + '><input type="radio" name="eti-' + key + '" value="' + v + '"' + (o[key] === v ? " checked" : "") + "><span>" + (mark || "") + name + "</span></label>").join("") + "</div></fieldset>";
    const check = (key, label) => '<label class="eti-check"><input type="checkbox" name="eti-' + key + '"' + (o[key] ? " checked" : "") + "><span>" + label + "</span></label>";
    const checks = (p.name ? check("showName", t.name) : "") + (isNum(p.tech) ? check("showTech", t.tech) : "");
    const swatch = (s) => '<i class="eti-dot" style="background:' + STYLES[s].bg + ";--dot:" + STYLES[s].on + '"></i>';

    const d = document.createElement("dialog");
    d.className = "eti-share"; d.dataset.mode = theme; d.lang = lang === "pt" ? "pt-BR" : lang;
    d.setAttribute("aria-labelledby", "eti-share-title");
    d.innerHTML = '<div class="eti-in"><header><h2 id="eti-share-title">' + (isProgress ? t.dialogProgress : t.dialogInterview) + '</h2>' +
      '<button type="button" class="eti-x" data-do="close" aria-label="' + t.close + '" title="' + t.close + '">' + ICON.close + "</button></header>" +
      '<div class="eti-cols"><section class="eti-left"><div class="eti-stage"><img alt=""></div><div class="eti-opts">' +
      radios("format", t.format, ["square", "landscape", "story"].map((f) => [f, t[f], t[f + "Tip"]])) +
      radios("lang", t.imageLang, [["en", "English"], ["es", "Español"], ["pt", "Português"]]) +
      radios("style", t.style, ["dark", "light", "vivid"].map((s) => [s, t[s], "", swatch(s)])) +
      (checks ? '<fieldset class="eti-field"><legend>' + t.show + '</legend><div class="eti-checks">' + checks + "</div></fieldset>" : "") +
      '</div></section><section class="eti-right"><div class="eti-main"><button type="button" class="eti-btn eti-primary" data-do="copy">' + ICON.copy + "<span>" + t.copy + "</span></button>" +
      '<button type="button" class="eti-btn" data-do="download">' + ICON.download + "<span>" + t.download + "</span></button>" +
      '<button type="button" class="eti-btn" data-do="share" hidden>' + ICON.share + "<span>" + t.share + "</span></button></div>" +
      '<div class="eti-note" role="status" aria-live="polite"></div>' +
      '<div class="eti-text"><div class="eti-row"><label for="eti-share-text">' + t.post + '</label><button type="button" class="eti-link" data-do="reset" hidden>' + t.reset + "</button></div>" +
      '<textarea id="eti-share-text" rows="9" spellcheck="false"></textarea><div class="eti-row"><small class="eti-count"></small><button type="button" class="eti-btn eti-small" data-do="text">' + ICON.copy + "<span>" + t.copyText + "</span></button></div></div>" +
      '<div class="eti-nets"><p class="eti-label">' + t.publish + '</p><div class="eti-netrow">' + NETS.map(([id, name]) =>
        '<button type="button" class="eti-btn" data-net="' + id + '" title="' + name + ": " + (id === "instagram" ? t.instaTab : t.newTab) + '">' + ICON[id] + "<span>" + name + "</span></button>").join("") + "</div>" +
      '<p class="eti-hint">' + fill(touch() ? t.hintTouch : t.hint, { key: "<kbd>" + KEY + "</kbd>" }) + " " + t.insta + "</p></div></section></div></div>";
    document.body.appendChild(d);
    const $ = (s) => d.querySelector(s), img = $("img"), area = $("textarea"), noteBox = $(".eti-note");
    const fileName = (format) => ["english-tech-interview", isProgress ? "progress" : "interview", p.date, format || o.format].filter(Boolean).join("-") + ".png";

    function note(kind, message, link) {
      clearTimeout(noteTimer);
      noteBox.className = "eti-note eti-" + kind;
      noteBox.innerHTML = (kind === "good" ? ICON.check : "") + "<span>" + esc(message) + (link ? ' <a href="' + esc(link[1]) + '" target="_blank" rel="noopener noreferrer">' + esc(link[0]) + "</a>" : "") + "</span>";
      noteBox.scrollIntoView({ block: "nearest" });
      noteTimer = setTimeout(() => { noteBox.className = "eti-note"; noteBox.innerHTML = ""; }, kind === "good" && !link ? 12000 : 60000);
    }

    /* The PNG is made at once, so that a click can copy without waiting. */
    function draw() {
      const mine = ++turn; blob = null;
      blobJob = new Promise((ok, no) => { try { render(p, o).toBlob((b) => (b ? ok(b) : no(new Error("empty"))), "image/png"); } catch (e) { no(e); } });
      [img.width, img.height] = SIZES[o.format];
      blobJob.then((b) => {
        if (mine !== turn) return;
        blob = b;
        const old = url; url = URL.createObjectURL(b);
        img.src = url;
        img.alt = fill(isProgress ? t.altProgress : t.altInterview, { level: p.level || "–", title: pick(p.title, lang) });
        if (old) setTimeout(() => URL.revokeObjectURL(old), 1000);
      }, () => { if (mine === turn) note("bad", t.failed); });
    }
    function count() {
      const n = Array.from(area.value).length;
      $(".eti-count").textContent = n > 280 ? fill(t.tooLong, { n }) : "";
      $('[data-do="reset"]').hidden = !edited;
    }
    function suggest() { area.value = suggestion(p, o.lang); edited = false; count(); }

    /* Call this first in a click: Safari needs the write to start inside the click, with a promise of the image. */
    async function copyImage() {
      if (!navigator.clipboard || !navigator.clipboard.write || !window.ClipboardItem) throw new Error("no clipboard");
      let item;
      try { item = new ClipboardItem({ "image/png": blob || blobJob }); } catch (e) { item = new ClipboardItem({ "image/png": await blobJob }); }
      await navigator.clipboard.write([item]);
    }
    const refused = (link) => note("bad", touch() ? t.refusedTouch : t.refused, link);
    let btnTimer = 0;
    async function doCopy(btn) {
      const face = (icon, s) => { btn.innerHTML = icon + "<span>" + s + "</span>"; };
      clearTimeout(btnTimer); face(ICON.copy, t.copying);
      try {
        await copyImage();
        face(ICON.check, t.copiedBtn); btn.classList.add("eti-done");
        note("good", touch() ? t.copiedTouch : fill(t.copied, { key: KEY }));
        btnTimer = setTimeout(() => { face(ICON.copy, t.copy); btn.classList.remove("eti-done"); }, 2600);
      } catch (e) { face(ICON.copy, t.copy); refused(); }
    }
    /* Instagram has no address that opens a post with a text, and it does not accept a pasted image: it needs the file. */
    async function doInstagram() {
      if (touch() && !$('[data-do="share"]').hidden) { doShare(); return; } // on a phone, the system sheet lists the app
      const site = "https://www.instagram.com/", link = [fill(t.openNet, { net: "Instagram" }), site];
      let textOk = true, tab = null;
      try { await navigator.clipboard.writeText(area.value.trim()); } catch (e) { textOk = false; }
      if (!await save(o.format === "landscape" ? "square" : o.format)) return; // a wide image would be cropped there
      if (!textOk) { note("bad", t.instaNoText, link); return; }
      try { tab = window.open("", "_blank"); if (tab) { tab.opener = null; tab.location.href = site; } } catch (e) { tab = null; }
      if (tab) note("good", fill(t.instaOpened, { key: KEY })); else note("good", t.instaBlocked, link);
    }
    async function doNet(id) {
      if (id === "instagram") { doInstagram(); return; }
      const [, name, base] = NETS.find((n) => n[0] === id), to = base + encodeURIComponent(area.value.trim());
      // Copy first: a new tab takes the focus, and a page without focus cannot write to the clipboard.
      try { await copyImage(); } catch (e) { refused([fill(t.openNet, { net: name }), to]); return; }
      let tab = null;
      try { tab = window.open("", "_blank"); if (tab) { tab.opener = null; tab.location.href = to; } } catch (e) { tab = null; }
      if (tab) note("good", fill(touch() ? t.openedTouch : t.opened, { net: name, key: KEY }));
      else note("good", t.blocked, [fill(t.openNet, { net: name }), to]);
    }
    async function save(format) {
      try {
        const b = format === o.format ? blob || await blobJob
          : await new Promise((ok, no) => render(p, Object.assign({}, o, { format })).toBlob((x) => (x ? ok(x) : no(new Error("empty"))), "image/png"));
        const a = document.createElement("a"), u = URL.createObjectURL(b);
        a.href = u; a.download = fileName(format); d.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(u), 10000);
        return true;
      } catch (e) { note("bad", t.failed); return false; }
    }
    async function doDownload() { if (await save(o.format)) note("good", t.downloaded); }
    async function doShare() {
      try { await navigator.share({ files: [new File([blob || await blobJob], fileName(), { type: "image/png" })], text: area.value.trim() }); }
      catch (e) { if (!e || e.name !== "AbortError") note("bad", t.shareFailed); }
    }
    async function doText() {
      try { await navigator.clipboard.writeText(area.value); note("good", t.textCopied); }
      catch (e) {
        area.focus(); area.select();
        let ok = false; try { ok = document.execCommand("copy"); } catch (e2) { /* the message below helps */ }
        note(ok ? "good" : "bad", ok ? t.textCopied : fill(t.textRefused, { key: COPYKEY }));
      }
    }

    d.addEventListener("change", (e) => {
      const key = (e.target.name || "").replace("eti-", "");
      if (!(key in o)) return;
      o[key] = e.target.type === "checkbox" ? e.target.checked : e.target.value;
      if (key !== "lang") kept[key] = o[key];
      if (key === "lang" && !edited) suggest();
      draw();
    });
    area.addEventListener("input", () => { edited = true; count(); });
    d.addEventListener("click", (e) => {
      if (e.target === d) return close(); // the area around the panel
      const b = e.target.closest("button"); if (!b) return;
      if (b.dataset.net) return void doNet(b.dataset.net);
      const run = { close, copy: () => doCopy(b), download: doDownload, share: doShare, text: doText, reset: () => { suggest(); area.focus(); } }[b.dataset.do];
      if (run) run();
    });
    d.addEventListener("keydown", (e) => {
      if (e.key !== "Tab") return;
      const all = Array.from(d.querySelectorAll("button, input, textarea, a[href]")).filter((n) => !n.hidden && n.getClientRects().length && (n.type !== "radio" || n.checked));
      const first = all[0], last = all[all.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    const root = document.documentElement, overflow = root.style.overflow;
    let gone = false;
    function close() { if (d.open) d.close(); done(); }
    function done() {
      if (gone) return; gone = true; current = null; turn++;
      clearTimeout(noteTimer); clearTimeout(btnTimer);
      root.style.overflow = overflow; if (url) URL.revokeObjectURL(url); d.remove();
      if (back && back.focus && back.isConnected) back.focus({ preventScroll: true });
    }
    d.addEventListener("close", done); // Esc arrives here

    try {
      const probe = new File([new Uint8Array(1)], "a.png", { type: "image/png" });
      if (navigator.share && navigator.canShare && navigator.canShare({ files: [probe] })) $('[data-do="share"]').hidden = false;
    } catch (e) { /* no share here */ }
    suggest(); draw();
    root.style.overflow = "hidden";
    current = { close };
    d.showModal();
    $('[data-do="copy"]').focus({ preventScroll: true });
  }

  window.ETIShare = { open, render, suggestion };
})();
