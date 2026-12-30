const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const calmMotion = matchMedia("(prefers-reduced-motion: reduce)");

// The words this file writes, in the page's language.
const WORDS = {
  fr: {
    scenes: [
      { lines: ["Jambes", "C’est noté"], hot: 1, say: "Une touche, et ta séance est notée." },
      { lines: ["4 blocs", "21 min"], say: "Ta routine, montée de A à Z." },
      { lines: ["Tabata", "8 × 20 s"], flood: true, say: "Huit tours, un chrono qui se lit de loin." },
      { lines: ["Squat", "80 kg"], hot: 1, say: "Les disques à mettre sont déjà calculés." },
      { lines: ["21 séances", "Décembre"], hot: 0, say: "Ton mois se remplit tout seul." },
    ],
    resumeShow: "Reprendre le carrousel", pauseShow: "Mettre le carrousel en pause",
    warm: ["Échauffement", "6 min"], strength: ["Squat arrière", "5 × 5"], tabata: ["Tabata", "8 tours"],
    amrap: ["AMRAP", "12 min"], emom: ["EMOM", "10 min"], calm: ["Retour au calme", "6 min"],
    moveUp: (name) => `Monter ${name}`, remove: (name) => `Retirer ${name}`,
    total: (minutes, blocks) => `${minutes}\u00a0minutes, ${blocks}\u00a0bloc${blocks > 1 ? "s" : ""}`,
    noBlock: "Ajoute un premier bloc", noSession: "Rien encore. Le repos compte aussi.", logged: "C’est noté",
    moves: ["Fentes sautées", "Gainage"],
    overTurn: "Huit tours sur huit", overLeft: "4 minutes", over: "Terminé", overCount: "Beau travail.",
    overNext: "Dans l’app, une touche et cette séance est dans ton journal.",
    turn: (round, rounds) => `Tour ${round} sur ${rounds}`, left: (time) => `${time} restantes`,
    phases: { ready: "Prépare-toi", work: "Effort", rest: "Repos" },
    soon: "Dans quelques secondes", thenWork: "Ensuite, 20 s d’effort", lastRound: "Dernier tour",
    thenRest: (move) => `Ensuite, repos 10 s puis ${move.toLowerCase()}`,
    pause: "Pause", resume: "Reprendre",
  },
  en: {
    scenes: [
      { lines: ["Legs", "Logged"], hot: 1, say: "One tap, and your session is logged." },
      { lines: ["4 blocks", "21 min"], say: "Your routine, built from A to Z." },
      { lines: ["Tabata", "8 × 20 s"], flood: true, say: "Eight rounds, and a timer you can read from afar." },
      { lines: ["Squat", "80 kg"], hot: 1, say: "The plates to load are already worked out." },
      { lines: ["21 sessions", "December"], hot: 0, say: "Your month fills itself in." },
    ],
    resumeShow: "Resume the carousel", pauseShow: "Pause the carousel",
    warm: ["Warm-up", "6 min"], strength: ["Back squat", "5 × 5"], tabata: ["Tabata", "8 rounds"],
    amrap: ["AMRAP", "12 min"], emom: ["EMOM", "10 min"], calm: ["Cool-down", "6 min"],
    moveUp: (name) => `Move ${name} up`, remove: (name) => `Remove ${name}`,
    total: (minutes, blocks) => `${minutes}\u00a0minutes, ${blocks}\u00a0block${blocks > 1 ? "s" : ""}`,
    noBlock: "Add a first block", noSession: "Nothing yet. Rest counts too.", logged: "Logged",
    moves: ["Jumping lunges", "Plank"],
    overTurn: "Eight rounds out of eight", overLeft: "4 minutes", over: "Done", overCount: "Nice work.",
    overNext: "In the app, one tap and this session is in your journal.",
    turn: (round, rounds) => `Round ${round} of ${rounds}`, left: (time) => `${time} left`,
    phases: { ready: "Get ready", work: "Work", rest: "Rest" },
    soon: "In a few seconds", thenWork: "Next, 20 s of work", lastRound: "Last round",
    thenRest: (move) => `Next, 10 s rest then ${move.toLowerCase()}`,
    pause: "Pause", resume: "Resume",
  },
}[document.documentElement.lang.slice(0, 2)];

const seenIn = (item, action, options) => new IntersectionObserver((entries) => action(entries.at(-1).isIntersecting), options).observe(item);

// The parts of the page arrive as they are reached, once.
{
  const arrive = new IntersectionObserver((entries) => {
    for (const { isIntersecting, target } of entries) if (isIntersecting) {
      arrive.unobserve(target);
      target.classList.add("in");
    }
  }, { rootMargin: "0px 0px -8% 0px" });
  for (const group of [".tout > *", ".side", ".diptych > *", ".note", ".tile", ".private .pill", ".qa", ".foot-top > *"]) {
    $$(group).forEach((item, i) => {
      item.classList.add("rv");
      item.style.setProperty("--wait", `${(i % 4) * 0.08}s`);
      arrive.observe(item);
    });
  }
}

// What follows the scroll: the page's tone, the bar, the three large words and the sentence that fills in.
{
  const parts = $$("[data-tone]").filter((part) => part !== document.body), bar = $(".top"), mark = $(".mark");
  const huge = $("#huge"), voices = $$("#huge span"), fill = $("#fill");
  fill.replaceChildren(...fill.textContent.split(" ").flatMap((word) => [Object.assign(document.createElement("span"), { textContent: word }), " "]));
  const words = $$("#fill span");
  let last = scrollY, asked = false;

  const follow = () => {
    asked = false;
    const height = innerHeight, y = scrollY;
    // The part that crosses the middle gives its tone. The end of the page is always the footer's.
    const end = y + height >= document.documentElement.scrollHeight - 4;
    const reached = parts.filter((part) => part.getBoundingClientRect().top < height * 0.55).at(-1);
    document.body.dataset.tone = end ? "gray" : reached?.dataset.tone ?? "white";
    if (Math.abs(y - last) > 6) { bar.classList.toggle("away", y > last && y > 240); last = y; }
    bar.classList.toggle("small", mark.getBoundingClientRect().bottom < 40);

    const box = huge.getBoundingClientRect();
    huge.style.setProperty("--p", calmMotion.matches ? 1 : Math.min(1, Math.max(0, (height - box.top) / (height * 0.5 + box.height))).toFixed(3));
    voices.forEach((voice) => voice.classList.toggle("lit", voice.getBoundingClientRect().top < height * 0.62));
    const line = fill.getBoundingClientRect();
    const read = (height * 0.86 - line.top) / (line.height + height * 0.2);
    words.forEach((word, i) => word.classList.toggle("lit", i < read * words.length));
  };
  const ask = () => { if (!asked) { asked = true; requestAnimationFrame(follow); } };
  addEventListener("scroll", ask, { passive: true });
  addEventListener("resize", ask);
  follow();
}

// The film. Its file holds the picture and, below it at half size, the outline of the person: with both, the page draws
// the room, then its type, then the person over it. The type changes each time the clip starts again.
const film = { hold() {} };
{
  const reel = $("#reel"), video = $("#film"), layers = $$(".words"), say = $(".say");
  const SCENES = WORDS.scenes;
  const SIZE = 400, CAP = 0.688;

  const painter = (canvas, whole) => {
    const gl = canvas.getContext("webgl", { premultipliedAlpha: true, preserveDrawingBuffer: true });
    if (!gl) return null;
    const program = gl.createProgram();
    for (const [kind, source] of [
      [gl.VERTEX_SHADER, "attribute vec2 p; varying vec2 v; void main() { v = vec2(p.x + 1., 1. - p.y) / 2.; gl_Position = vec4(p, 0., 1.); }"],
      [gl.FRAGMENT_SHADER, `precision mediump float; varying vec2 v; uniform sampler2D film; void main() {
        vec3 color = texture2D(film, vec2(v.x, v.y * .6667)).rgb;
        float person = smoothstep(.2, .6, texture2D(film, vec2(v.x * .5, .6687 + v.y * .33)).r) * step(.35, v.x);
        gl_FragColor = ${whole ? "vec4(color, 1.)" : "vec4(color * person, person)"}; }`],
    ]) {
      const shader = gl.createShader(kind);
      gl.shaderSource(shader, source); gl.compileShader(shader); gl.attachShader(program, shader);
    }
    gl.linkProgram(program); gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.bindAttribLocation(program, 0, "p");
    gl.vertexAttribPointer(gl.getAttribLocation(program, "p"), 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    for (const [name, value] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, name, value);
    return () => {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, video);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    };
  };
  const paint = [painter($(".room"), true), painter($(".body"), false)];

  let shown = -1, sets = [], seen = false, held = false, last = 0;
  const show = (index) => {
    shown = index;
    const scene = SCENES[index];
    for (const { line } of sets) { line.classList.add("out"); setTimeout(() => line.remove(), 700); }
    sets = layers.flatMap((layer) => scene.lines.map((text, row) => {
      const line = document.createElement("div");
      line.className = row ? "line low" : "line";
      for (const letter of text) {
        const b = document.createElement("b");
        b.textContent = letter;
        if (scene.hot === row) b.className = "hot";
        line.append(b);
      }
      layer.append(line);
      return { line, row, tall: /[ÉÈÀ]/i.test(text.normalize("NFC")) && /[éèàÉÈÀ]/.test(text) ? 0.9 : CAP };
    }));
    for (const set of sets) {
      // Where the baseline is in the line's box, and the ink's width without the last letter's spacing.
      const mark = document.createElement("i");
      mark.style.cssText = "display:inline-block;width:0;height:0";
      set.line.append(mark);
      set.base = mark.offsetTop;
      set.wide = mark.offsetLeft + SIZE * 0.01;
      mark.remove();
    }
    reel.classList.toggle("flooded", Boolean(scene.flood));
    say.replaceChildren(Object.assign(document.createElement("span"), { textContent: scene.say }));
    fit();
  };
  const fit = () => {
    const narrow = innerWidth <= 860, side = narrow ? 16 : reel.clientWidth * 0.024, gap = narrow ? 12 : 18;
    const top = side, bottom = narrow ? 118 : 82, room = reel.clientHeight - top - bottom - gap;
    const first = room / 2;
    for (const { line, row, tall, base, wide } of sets) {
      const across = (reel.clientWidth - side * 2) / wide, up = (row ? room - first : first) / (tall * SIZE);
      line.style.transform = `translate(${side}px, ${row ? top + first + gap : top}px) scale(${across}, ${up}) translate(${-SIZE * 0.023}px, ${tall * SIZE - base}px)`;
    }
  };

  const draw = () => {
    if (video.readyState < 2) return;
    paint.forEach((one) => one?.());
    const now = video.currentTime;
    if (now < last - 1) show((shown + 1) % SCENES.length);
    last = now;
  };
  let asked = false;
  const tick = () => { asked = false; draw(); if (!video.paused) ask(); };
  const ask = () => {
    if (asked) return;
    asked = true;
    if (video.requestVideoFrameCallback) video.requestVideoFrameCallback(tick); else requestAnimationFrame(tick);
  };
  const plan = () => {
    if (seen && !held && !calmMotion.matches) video.play().then(ask, () => {}); // Refused on low power: the still image stays.
    else video.pause();
  };
  film.hold = (now) => { held = now; plan(); };
  video.addEventListener("loadeddata", draw);
  addEventListener("resize", fit);
  document.fonts.load("900 40px 'Archivo Black Wide'").finally(() => { show(0); draw(); });
  seenIn(reel, (now) => { seen = now; plan(); }, { threshold: 0.15 });
}

// The app's four screens. The bar that fills up is the clock: when it is full, the next one comes.
{
  const media = $(".media"), dots = $$(".dots button"), pause = $("#show-pause");
  const show = (index) => {
    for (const group of [$$(".slide"), $$(".shot")]) group.forEach((item, i) => item.classList.toggle("on", i === index));
    dots.forEach((dot, i) => i === index ? dot.setAttribute("aria-current", "true") : dot.removeAttribute("aria-current"));
  };
  dots.forEach((dot, i) => {
    dot.addEventListener("click", () => show(i));
    dot.addEventListener("animationend", () => show((i + 1) % dots.length));
  });
  pause.hidden = calmMotion.matches;
  pause.addEventListener("click", () => {
    const still = pause.getAttribute("aria-pressed") === "false";
    pause.setAttribute("aria-pressed", String(still));
    pause.setAttribute("aria-label", still ? WORDS.resumeShow : WORDS.pauseShow);
    media.classList.toggle("playing", !still);
  });
  seenIn(media, (seen) => media.classList.toggle("playing", seen && pause.getAttribute("aria-pressed") === "false"), { threshold: 0.3 });
}

// Small things that take turns: the line in the bar.
if (!calmMotion.matches) {
  const lines = $$(".news span");
  let line = 0;
  setInterval(() => {
    if (document.hidden) return;
    lines.forEach((item) => item.classList.remove("gone"));
    lines[line].classList.replace("on", "gone");
    line = (line + 1) % lines.length;
    lines[line].classList.add("on");
  }, 4000);
}

// The formats: the open one shows its session, then opens the next. A touch chooses one, and it stays.
{
  const list = $("#formats"), items = $$(".format"), heads = $$(".format button"), clips = $$(".format video");
  let seen = false;
  const play = () => items.forEach((item, i) => {
    if (seen && item.classList.contains("on") && !calmMotion.matches) clips[i].play().catch(() => {}); else clips[i].pause();
  });
  const open = (index) => {
    items.forEach((item, i) => {
      item.classList.toggle("on", i === index);
      heads[i].setAttribute("aria-expanded", String(i === index));
    });
    play();
  };
  items.forEach((item, i) => {
    heads[i].addEventListener("click", () => { list.classList.add("chosen"); open(i); });
    item.querySelector(".f-time").addEventListener("animationend", () => open((i + 1) % items.length));
  });
  seenIn(list, (now) => { seen = now; list.classList.toggle("playing", now); play(); }, { threshold: 0.25 });
}

// The gallery's filters.
{
  const tabs = $$(".tabs button");
  const count = $("#count"), all = count.textContent;
  tabs.forEach((tab) => tab.addEventListener("click", () => {
    const tag = tab.dataset.tag;
    let shown = 0;
    tabs.forEach((other) => other.setAttribute("aria-pressed", String(other === tab)));
    $$(".tile").forEach((tile) => {
      tile.hidden = tag !== "" && !tile.dataset.tags.split(" ").includes(tag);
      if (!tile.hidden) shown += 1;
    });
    count.textContent = tag ? `${tab.textContent.toLowerCase()} (${shown})` : all;
  }));
}

// A routine built block by block, as in the app: add, move up, remove; the length follows.
{
  const KINDS = {
    warm: [...WORDS.warm, 6, "#ffffff"],
    strength: [...WORDS.strength, 5, "#a4a4ab"],
    tabata: [...WORDS.tabata, 4, "#ff4d2e"],
    amrap: [...WORDS.amrap, 12, "#ff9d8a"],
    emom: [...WORDS.emom, 10, "#d3d3d7"],
    calm: [...WORDS.calm, 6, "#6c6c74"],
  };
  const LIMIT = 7;
  const list = $("#blocks"), strip = $(".strip"), total = $("#total"), adders = $$(".add button");
  let blocks = ["warm", "strength", "tabata", "calm"];
  let fresh = -1; // The block that has just been added.

  const control = (label, path, action, disabled = false) => {
    const button = document.createElement("button");
    button.type = "button";
    button.disabled = disabled;
    button.setAttribute("aria-label", label);
    button.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>`;
    button.addEventListener("click", action);
    return button;
  };
  const render = () => {
    strip.replaceChildren(...blocks.map((kind, i) => {
      const part = document.createElement("i");
      part.className = i === fresh ? "new" : "";
      part.style.cssText = `--m:${KINDS[kind][2]};--c:${KINDS[kind][3]}`;
      return part;
    }));
    list.replaceChildren(...blocks.map((kind, i) => {
      const [name, detail, , color] = KINDS[kind];
      const row = document.createElement("li"), title = document.createElement("strong"), side = document.createElement("span");
      row.style.setProperty("--c", color);
      row.className = i === fresh ? "new" : "";
      title.textContent = name;
      side.textContent = detail;
      row.append(title, side,
        control(WORDS.moveUp(name), "M12 19V5M6 11l6-6 6 6", () => { [blocks[i - 1], blocks[i]] = [blocks[i], blocks[i - 1]]; render(); list.children[i - 1].querySelector("button:not(:disabled)").focus(); }, i === 0),
        control(WORDS.remove(name), "m7 7 10 10M17 7 7 17", () => { blocks.splice(i, 1); render(); (list.children[Math.min(i, blocks.length - 1)]?.lastElementChild ?? adders[0]).focus(); }));
      return row;
    }));
    const minutes = blocks.reduce((sum, kind) => sum + KINDS[kind][2], 0);
    total.textContent = blocks.length ? WORDS.total(minutes, blocks.length) : WORDS.noBlock;
    adders.forEach((button) => { button.disabled = blocks.length >= LIMIT; });
    fresh = -1;
  };
  // A new block goes before the cool-down, when there is one.
  adders.forEach((button) => button.addEventListener("click", () => {
    fresh = blocks.at(-1) === "calm" ? blocks.length - 1 : blocks.length;
    blocks.splice(fresh, 0, button.dataset.block);
    render();
  }));
  render();

  // The first time it is seen, the routine builds itself, unless someone gets to it first.
  if (!calmMotion.matches) {
    const panel = $(".build");
    let steps = 0;
    list.style.minHeight = `${list.offsetHeight}px`;
    const finish = () => { clearInterval(steps); steps = 0; seen.disconnect(); list.style.minHeight = ""; };
    const seen = new IntersectionObserver((entries) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      seen.disconnect();
      const plan = blocks;
      blocks = [];
      render();
      steps = setInterval(() => {
        fresh = blocks.length;
        blocks.push(plan[blocks.length]);
        render();
        if (blocks.length === plan.length) finish();
      }, 420);
      const settle = () => { if (steps) { finish(); blocks = [...plan]; render(); } };
      for (const type of ["pointerdown", "focusin", "click"]) panel.addEventListener(type, settle, { once: true, capture: true });
    }, { threshold: 0.4 });
    seen.observe(panel);
  }
}

// One touch, one line in the journal.
{
  const today = $("#today");
  const empty = () => {
    if (today.childElementCount) return;
    const words = document.createElement("p");
    words.textContent = WORDS.noSession;
    today.append(words);
  };
  $$(".chips button").forEach((chip) => chip.addEventListener("click", () => {
    const zone = chip.textContent, on = chip.getAttribute("aria-pressed") !== "true";
    chip.setAttribute("aria-pressed", String(on));
    if (on) {
      today.querySelector("p")?.remove();
      const row = $("#today .row")?.cloneNode(true) ?? Object.assign(document.createElement("div"), { className: "row", innerHTML: `<strong></strong><span>${WORDS.logged}</span>` });
      row.querySelector("strong").textContent = zone;
      today.append(row);
    } else {
      $$("#today .row").find((row) => row.querySelector("strong").textContent === zone)?.remove();
      empty();
    }
  }));
}

// A real Tabata: eight times twenty seconds of effort and ten of rest. Like the app's, it follows
// the clock and not its own ticks, so a tab left in the background catches up.
{
  const LEAD = 5, WORK = 20, REST = 10, ROUNDS = 8;
  const TOTAL = LEAD + ROUNDS * (WORK + REST) - REST; // The last effort is the end.
  const { moves } = WORDS;
  const poster = $("#try"), art = $("#reel"), dialog = $("#timer"), pause = $("#t-pause"), sound = $("#t-sound"), end = $("#t-end");
  const bars = $$("#timer .t-bars i");
  const themeColor = $('meta[name="theme-color"]');
  let startedAt = 0, pausedAt = null, lastSecond = null, lastPhase = "", timer = 0, audio = null, lock = null;

  const write = (id, text) => { const node = $(id); if (node.textContent !== text) node.textContent = text; };

  const beep = (frequency, length = 0.12) => {
    if (!audio || sound.getAttribute("aria-pressed") !== "true") return;
    const tone = audio.createOscillator(), volume = audio.createGain();
    tone.frequency.value = frequency;
    volume.gain.setValueAtTime(0.25, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + length);
    tone.connect(volume).connect(audio.destination);
    tone.start();
    tone.stop(audio.currentTime + length);
  };

  // Where the session is after so many seconds.
  const at = (elapsed) => {
    if (elapsed < LEAD) return { phase: "ready", round: 0, left: LEAD - elapsed, done: 0 };
    if (elapsed >= TOTAL) return { phase: "over", round: ROUNDS, left: 0, done: 0 };
    const time = elapsed - LEAD, round = Math.floor(time / (WORK + REST)), inside = time % (WORK + REST);
    return inside < WORK
      ? { phase: "work", round, left: WORK - inside, done: inside / WORK }
      : { phase: "rest", round, left: WORK + REST - inside, done: 1 };
  };

  const render = () => {
    const elapsed = ((pausedAt ?? Date.now()) - startedAt) / 1000;
    const { phase, round, left, done } = at(elapsed);
    const second = Math.ceil(left);
    const move = moves[round % moves.length], next = moves[(round + 1) % moves.length];
    dialog.className = { ready: "effort", work: "effort", rest: "calm", over: "effort over" }[phase];
    bars.forEach((bar, i) => {
      bar.style.setProperty("--done", i < round || phase === "over" ? 1 : i === round ? done : 0);
      bar.classList.toggle("now", i === round && (phase === "work" || phase === "ready"));
    });
    if (phase === "over") {
      write("#t-turn", WORDS.overTurn);
      write("#t-left", WORDS.overLeft);
      write("#t-phase", WORDS.over);
      write("#t-count", WORDS.overCount);
      write("#t-move", "");
      write("#t-next", WORDS.overNext);
      pause.hidden = true;
      end.hidden = false;
    } else {
      const total = Math.ceil(TOTAL - Math.max(elapsed, LEAD));
      write("#t-turn", WORDS.turn(Math.min(round + 1, ROUNDS), ROUNDS));
      write("#t-left", WORDS.left(`${Math.floor(total / 60)}:${String(total % 60).padStart(2, "0")}`));
      write("#t-phase", WORDS.phases[phase]);
      write("#t-count", String(second));
      write("#t-move", phase === "rest" ? next : move);
      write("#t-next", phase === "ready" ? WORDS.soon : phase === "rest" ? WORDS.thenWork
        : round === ROUNDS - 1 ? WORDS.lastRound : WORDS.thenRest(next));
    }
    const key = `${phase}${round}`;
    if (key !== lastPhase) {
      if (lastPhase) beep(phase === "work" ? 880 : 440, 0.5);
      lastPhase = key;
      themeColor.content = { rest: "#0b0b0c", over: "#ffffff" }[phase] ?? "#ff4d2e";
      if (phase === "over") stop();
    } else if (second !== lastSecond && second <= 3 && pausedAt === null) beep(660);
    lastSecond = second;
  };

  const run = () => { clearInterval(timer); timer = setInterval(render, 100); };
  // Keeps the screen on, where the browser allows it.
  const stayAwake = async () => { try { lock = await navigator.wakeLock?.request("screen"); } catch { lock = null; } };
  const stop = () => { clearInterval(timer); lock?.release().catch(() => {}); lock = null; };

  const morph = (change, from, to) => {
    if (!document.startViewTransition || calmMotion.matches) return change();
    from.style.viewTransitionName = "poster";
    const transition = document.startViewTransition(() => {
      from.style.viewTransitionName = "";
      to.style.viewTransitionName = "poster";
      change();
    });
    transition.finished.finally(() => { to.style.viewTransitionName = ""; });
  };

  poster.addEventListener("click", () => {
    try { audio ??= new AudioContext(); audio.resume(); } catch { audio = null; }
    pausedAt = null; lastPhase = ""; lastSecond = null;
    pause.hidden = false; end.hidden = true; pause.textContent = WORDS.pause;
    startedAt = Date.now();
    morph(() => { dialog.showModal(); render(); pause.focus({ focusVisible: false }); }, art, dialog);
    document.documentElement.style.overflow = "hidden";
    film.hold(true);
    run();
    stayAwake();
  });

  pause.addEventListener("click", () => {
    if (pausedAt === null) {
      pausedAt = Date.now();
      stop();
      pause.textContent = WORDS.resume;
    } else {
      startedAt += Date.now() - pausedAt;
      pausedAt = null;
      pause.textContent = WORDS.pause;
      run();
      stayAwake();
    }
  });
  sound.addEventListener("click", () => sound.setAttribute("aria-pressed", String(sound.getAttribute("aria-pressed") !== "true")));

  const close = () => morph(() => dialog.close(), dialog, art);
  $("#t-close").addEventListener("click", close);
  dialog.addEventListener("cancel", (event) => { event.preventDefault(); close(); });
  dialog.addEventListener("close", () => {
    stop();
    themeColor.content = "#ffffff";
    document.documentElement.style.overflow = "";
    film.hold(false);
    poster.focus({ focusVisible: false });
  });
  // The browser drops the lock when the tab is hidden.
  document.addEventListener("visibilitychange", () => { if (!document.hidden && dialog.open && pausedAt === null && lastPhase !== `over${ROUNDS}`) stayAwake(); });
}
