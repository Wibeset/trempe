// The timer: the real Tabata of the home page, and the Tabata, EMOM and AMRAP pages. Like the app's, it follows the clock
// and not its own ticks, so a tab left in the background catches up. Nothing is stored: a page's settings are in its address.
{
  const $ = (selector) => document.querySelector(selector);
  const calmMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const clock = (seconds) => `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
  const T = {
    fr: {
      tours: (n) => `${n} tour${n > 1 ? "s" : ""}`, minutes: (time) => time.endsWith(":00") ? `${parseInt(time)} minute${parseInt(time) > 1 ? "s" : ""}` : time,
      turn: (round, rounds) => `Tour ${round} sur ${rounds}`, minute: (round, rounds) => `Minute ${round} sur ${rounds}`,
      left: (time) => `${time} restantes`, phases: { ready: "Prépare-toi", work: "Effort", rest: "Repos" },
      over: "Terminé", overCount: "Beau travail.", overNext: "Dans l’app, une touche et cette séance est dans ton journal.",
      soon: "Dans quelques secondes", thenWork: (s) => `Ensuite, ${s} s d’effort`, last: "Dernier tour",
      thenRest: (s, move) => move ? `Ensuite, repos ${s} s puis ${move.toLowerCase()}` : `Ensuite, repos ${s} s`,
      emom: "Fini avant le signal ? Repose-toi.", amrap: "Touche « + 1 tour » à la fin de chaque tour.",
      pause: "Pause", resume: "Reprendre", score: (tours, time) => `${tours} en ${time}`,
    },
    en: {
      tours: (n) => `${n} round${n === 1 ? "" : "s"}`, minutes: (time) => time.endsWith(":00") ? `${parseInt(time)} minute${parseInt(time) > 1 ? "s" : ""}` : time,
      turn: (round, rounds) => `Round ${round} of ${rounds}`, minute: (round, rounds) => `Minute ${round} of ${rounds}`,
      left: (time) => `${time} left`, phases: { ready: "Get ready", work: "Work", rest: "Rest" },
      over: "Done", overCount: "Nice work.", overNext: "In the app, one tap and this session is in your journal.",
      soon: "In a few seconds", thenWork: (s) => `Next, ${s} s of work`, last: "Last round",
      thenRest: (s, move) => move ? `Next, ${s} s rest then ${move.toLowerCase()}` : `Next, ${s} s rest`,
      emom: "Done before the beep? Rest.", amrap: "Tap “+ 1 round” at the end of each round.",
      pause: "Pause", resume: "Resume", score: (tours, time) => `${tours} in ${time}`,
    },
  }[document.documentElement.lang.slice(0, 2)];

  const LEAD = 5;
  const start = $("#try"), dialog = $("#timer"), pause = $("#t-pause"), add = $("#t-add"), sound = $("#t-sound"), end = $("#t-end");
  const setup = $(".setup"), art = $("#reel") ?? setup, themeColor = $('meta[name="theme-color"]');
  const mode = start.dataset.mode, moves = start.dataset.moves?.split("|") ?? [];
  let plan = { work: 20, rest: 10, rounds: 8 };
  let bars = [], score = 0, startedAt = 0, pausedAt = null, lastSecond = null, lastPhase = "", timer = 0, audio = null, lock = null;

  const length = () => plan.rounds * (plan.work + plan.rest) - plan.rest; // The last effort is the end.
  const write = (id, text) => { const node = $(id); if (node.textContent !== text) node.textContent = text; };

  // The settings of a page: a field each, its two buttons, and the ready-made ones.
  if (setup) {
    const fields = [...setup.querySelectorAll("input")], sets = [...setup.querySelectorAll("[data-set]")];
    const asked = new URLSearchParams(location.search);
    const fit = (field, value) => Math.min(+field.max, Math.max(+field.min, Math.round(value) || +field.defaultValue));
    const read = () => {
      const now = Object.fromEntries(fields.map((field) => [field.name, fit(field, +field.value)]));
      plan = mode === "tabata" ? now : mode === "emom" ? { work: now.every, rest: 0, rounds: now.rounds } : { work: 60, rest: 0, rounds: now.minutes };
      const total = clock(length());
      write("#total", total);
      $("#total").style.setProperty("--n", total.length);
      // The session drawn: an effort, a rest, an effort…
      $(".rhythm").replaceChildren(...Array.from({ length: plan.rounds }, (_, i) => {
        const parts = [["work", plan.work]];
        if (plan.rest && i < plan.rounds - 1) parts.push(["pause", plan.rest]);
        return parts.map(([name, seconds]) => {
          const part = document.createElement("i");
          part.className = name;
          part.style.flexGrow = seconds;
          return part;
        });
      }).flat());
      for (const set of sets) set.setAttribute("aria-pressed", String(set.dataset.set === fields.map((field) => now[field.name]).join(",")));
      return now;
    };
    const keep = () => {
      const now = read(), usual = fields.every((field) => now[field.name] === +field.defaultValue);
      history.replaceState(null, "", usual ? location.pathname : `?${new URLSearchParams(now)}`);
    };
    for (const field of fields) {
      if (asked.has(field.name)) field.value = fit(field, +asked.get(field.name));
      field.addEventListener("input", read);
      field.addEventListener("change", () => { field.value = fit(field, +field.value); keep(); });
      for (const button of field.parentElement.querySelectorAll("button")) button.addEventListener("click", () => {
        field.value = fit(field, +field.value + button.dataset.step * field.step);
        keep();
      });
    }
    for (const set of sets) set.addEventListener("click", () => {
      set.dataset.set.split(",").forEach((value, i) => { fields[i].value = value; });
      keep();
    });
    setup.addEventListener("submit", (event) => event.preventDefault());
    read();
  }

  const beep = (frequency, seconds = 0.12) => {
    if (!audio || sound.getAttribute("aria-pressed") !== "true") return;
    const tone = audio.createOscillator(), volume = audio.createGain();
    tone.frequency.value = frequency;
    volume.gain.setValueAtTime(0.25, audio.currentTime);
    volume.gain.exponentialRampToValueAtTime(0.001, audio.currentTime + seconds);
    tone.connect(volume).connect(audio.destination);
    tone.start();
    tone.stop(audio.currentTime + seconds);
  };

  // Where the session is after so many seconds. An AMRAP is one long effort, shown a minute at a time.
  const at = (elapsed) => {
    const { work, rest, rounds } = plan, time = elapsed - LEAD;
    if (time < 0) return { phase: "ready", round: 0, left: -time, done: 0 };
    if (time >= length()) return { phase: "over", round: rounds, left: 0, done: 0 };
    const round = Math.floor(time / (work + rest)), inside = time % (work + rest);
    if (inside >= work) return { phase: "rest", round, left: work + rest - inside, done: 1 };
    return { phase: "work", round, left: mode === "amrap" ? length() - time : work - inside, done: inside / work };
  };

  const render = () => {
    const elapsed = ((pausedAt ?? Date.now()) - startedAt) / 1000;
    const { phase, round, left, done } = at(elapsed), { work, rest, rounds } = plan;
    const second = Math.ceil(left), last = round === rounds - 1;
    const move = moves[round % moves.length] ?? "", next = moves[(round + 1) % moves.length] ?? "";
    dialog.className = { ready: "effort", work: "effort", rest: "calm", over: "effort over" }[phase];
    dialog.classList.toggle("long", phase !== "over" && second > 59);
    bars.forEach((bar, i) => {
      bar.style.setProperty("--done", i < round || phase === "over" ? 1 : i === round ? done : 0);
      bar.classList.toggle("now", i === round && (phase === "work" || phase === "ready"));
    });
    add.hidden = mode !== "amrap" || phase !== "work";
    if (phase === "over") {
      write("#t-turn", mode === "amrap" ? T.score(T.tours(score), T.minutes(clock(length()))) : T.tours(rounds));
      write("#t-left", mode === "amrap" ? "" : T.minutes(clock(length())));
      write("#t-phase", T.over);
      write("#t-count", T.overCount);
      write("#t-move", "");
      write("#t-next", T.overNext);
      pause.hidden = true;
      end.hidden = false;
    } else {
      const total = Math.ceil(length() + LEAD - Math.max(elapsed, LEAD));
      write("#t-turn", mode === "amrap" ? "AMRAP" : (mode === "emom" && work === 60 ? T.minute : T.turn)(round + 1, rounds));
      write("#t-left", mode === "amrap" ? T.minutes(clock(length())) : T.left(clock(total)));
      write("#t-phase", T.phases[phase]);
      write("#t-count", second > 59 ? clock(second) : String(second));
      write("#t-move", mode === "amrap" ? T.tours(score) : phase === "rest" ? next : move);
      write("#t-next", phase === "ready" ? T.soon : mode === "amrap" ? T.amrap : phase === "rest" ? T.thenWork(work)
        : last ? T.last : mode === "emom" ? T.emom : T.thenRest(rest, next));
    }
    const key = mode === "amrap" ? phase : `${phase}${round}`;
    if (key !== lastPhase) {
      if (lastPhase) beep(phase === "work" ? 880 : 440, 0.5);
      lastPhase = key;
      if (phase === "over") stop();
    } else if (second !== lastSecond && second <= 3 && pausedAt === null) beep(660);
    themeColor.content = { rest: "#0b0b0c", over: "#ffffff" }[phase] ?? "#ff4d2e";
    lastSecond = second;
  };

  const run = () => { clearInterval(timer); timer = setInterval(render, 100); };
  // Keeps the screen on, where the browser allows it.
  const stayAwake = async () => { try { lock = await navigator.wakeLock?.request("screen"); } catch { lock = null; } };
  const stop = () => { clearInterval(timer); lock?.release().catch(() => {}); lock = null; };
  const tell = (open) => document.dispatchEvent(new CustomEvent("timer", { detail: open })); // The film stops meanwhile.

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

  start.addEventListener("click", () => {
    try { audio ??= new AudioContext(); audio.resume(); } catch { audio = null; }
    pausedAt = null; lastPhase = ""; lastSecond = null; score = 0;
    pause.hidden = false; end.hidden = true; pause.textContent = T.pause;
    bars = Array.from({ length: plan.rounds }, (_, i) => {
      const bar = document.createElement("i");
      bar.style.height = `${62 + 35 * i / Math.max(1, plan.rounds - 1)}%`;
      return bar;
    });
    $(".t-bars").replaceChildren(...bars);
    startedAt = Date.now();
    morph(() => { dialog.showModal(); render(); pause.focus({ focusVisible: false }); }, art, dialog);
    document.documentElement.style.overflow = "hidden";
    tell(true);
    run();
    stayAwake();
  });

  pause.addEventListener("click", () => {
    if (pausedAt === null) {
      pausedAt = Date.now();
      stop();
      pause.textContent = T.resume;
    } else {
      startedAt += Date.now() - pausedAt;
      pausedAt = null;
      pause.textContent = T.pause;
      run();
      stayAwake();
    }
  });
  add.addEventListener("click", () => { score += 1; render(); });
  sound.addEventListener("click", () => sound.setAttribute("aria-pressed", String(sound.getAttribute("aria-pressed") !== "true")));

  const close = () => morph(() => dialog.close(), dialog, art);
  $("#t-close").addEventListener("click", close);
  dialog.addEventListener("cancel", (event) => { event.preventDefault(); close(); });
  dialog.addEventListener("close", () => {
    stop();
    themeColor.content = "#ffffff";
    document.documentElement.style.overflow = "";
    tell(false);
    start.focus({ focusVisible: false });
  });
  // The browser drops the lock when the tab is hidden.
  document.addEventListener("visibilitychange", () => { if (!document.hidden && dialog.open && pausedAt === null && !lastPhase.startsWith("over")) stayAwake(); });
}
