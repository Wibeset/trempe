// The plate calculator. The plates, the bar and the order are the app's (Load.swift). Nothing is stored: the settings are in the address.
{
  const $ = (selector) => document.querySelector(selector);
  const T = {
    fr: { side: "de chaque côté", alone: "La barre seule", light: "La barre pèse déjà plus que ça", near: (w) => `Avec ces disques, le plus proche en dessous est ${w}.`, same: (w) => `Soit ${w}` },
    en: { side: "on each side", alone: "Just the bar", light: "The bar already weighs more than that", near: (w) => `With these plates, the closest below is ${w}.`, same: (w) => `That’s ${w}` },
  }[document.documentElement.lang.slice(0, 2)];
  const UNITS = {
    kg: { plates: [25, 20, 15, 10, 5, 2.5, 1.25], bar: 20, weight: 100, step: 2.5, most: 500 },
    lb: { plates: [45, 35, 25, 10, 5, 2.5], bar: 45, weight: 225, step: 5, most: 1100 },
  };
  const PER_KG = 2.2046226218;
  const number = (value) => value.toLocaleString(document.documentElement.lang, { maximumFractionDigits: 2 });
  const weight = $("#p-weight"), bar = $("#p-bar"), rack = $("#p-plates");
  const units = [...document.querySelectorAll("[data-unit]")];
  let unit = "kg", without = new Set();

  // Heaviest first, as in the app. When a missing plate leaves a gap, the fewest plates that reach the most weight.
  const load = (side, plates) => {
    const quick = [];
    let left = side;
    for (const plate of plates) while (left >= plate) { quick.push(plate); left -= plate; }
    if (!plates.length || left < 125) return quick;
    const best = [[]];
    for (let sum = 125; sum <= side; sum += 125) {
      for (const plate of plates) {
        const before = best[sum - plate];
        if (before && (!best[sum] || before.length + 1 < best[sum].length)) best[sum] = [...before, plate];
      }
    }
    for (let sum = Math.floor(side / 125) * 125; sum > side - left; sum -= 125) if (best[sum]) return best[sum].sort((a, b) => b - a);
    return quick;
  };

  const value = (field, most, usual) => {
    const typed = parseFloat(field.value);
    return Number.isFinite(typed) ? Math.min(most, Math.max(0, typed)) : usual;
  };

  const read = () => {
    const kind = UNITS[unit], total = value(weight, kind.most, 0), empty = value(bar, kind.most, 0);
    // In hundredths, so 1.25 stays exact.
    const side = Math.floor(Math.round((total - empty) * 100) / 2);
    const plates = side < 0 ? [] : load(side, kind.plates.filter((plate) => !without.has(plate)).map((plate) => plate * 100)).map((plate) => plate / 100);
    const real = empty + 2 * plates.reduce((sum, plate) => sum + plate, 0);
    $("#p-side").textContent = side < 0 ? T.light : plates.length ? plates.map(number).join(" + ") : T.alone;
    $("#p-each").textContent = plates.length ? `${unit} ${T.side}` : "";
    weight.style.setProperty("--n", Math.max(3, weight.value.length)); // Long numbers get smaller.
    const other = unit === "kg" ? `${number(Math.round(real * PER_KG * 10) / 10)} lb` : `${number(Math.round(real / PER_KG * 10) / 10)} kg`;
    $("#p-note").textContent = side < 0 ? "" : `${Math.abs(real - total) > 0.001 ? `${T.near(`${number(real)} ${unit}`)} ` : ""}${T.same(other)}`;
    const heaviest = kind.plates[0], picture = $("#p-bar-picture");
    picture.classList.toggle("many", plates.length > 6);
    picture.replaceChildren(...plates.map((plate) => {
      const disc = document.createElement("i");
      disc.style.height = `${38 + 62 * Math.sqrt(plate / heaviest)}%`;
      disc.classList.toggle("heavy", plate >= heaviest * 0.55);
      disc.textContent = number(plate);
      return disc;
    }));
    return { total, empty };
  };

  const keep = () => {
    const { total, empty } = read(), kind = UNITS[unit], asked = new URLSearchParams({ unit, weight: total });
    if (empty !== kind.bar) asked.set("bar", empty);
    if (without.size) asked.set("without", [...without].join("-"));
    history.replaceState(null, "", `?${asked}`);
  };

  const choose = (name) => {
    unit = name;
    for (const button of units) button.setAttribute("aria-pressed", String(button.dataset.unit === unit));
    for (const label of document.querySelectorAll(".p-unit")) label.textContent = unit;
    rack.replaceChildren(...UNITS[unit].plates.map((plate) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = number(plate);
      button.setAttribute("aria-label", `${number(plate)} ${unit}`);
      button.setAttribute("aria-pressed", String(!without.has(plate)));
      button.addEventListener("click", () => {
        if (!without.delete(plate)) without.add(plate);
        button.setAttribute("aria-pressed", String(!without.has(plate)));
        keep();
      });
      return button;
    }));
  };

  for (const button of units) button.addEventListener("click", () => {
    const next = button.dataset.unit;
    if (next === unit) return;
    // The same load in the other unit, on a step its plates can make.
    const { total } = read(), step = UNITS[next].step;
    weight.value = Math.round(total * (next === "lb" ? PER_KG : 1 / PER_KG) / step) * step;
    bar.value = UNITS[next].bar;
    without = new Set();
    choose(next);
    keep();
  });
  for (const field of [weight, bar]) {
    field.addEventListener("input", read);
    field.addEventListener("change", () => { field.value = value(field, UNITS[unit].most, field === bar ? UNITS[unit].bar : UNITS[unit].weight); keep(); });
    for (const button of field.parentElement.querySelectorAll("[data-step]")) button.addEventListener("click", () => {
      const { step, most } = UNITS[unit], way = +button.dataset.step, now = value(field, most, 0) / step;
      field.value = Math.min(most, Math.max(0, (way > 0 ? Math.floor(now + 0.001) + 1 : Math.ceil(now - 0.001) - 1) * step));
      keep();
    });
  }
  $(".setup").addEventListener("submit", (event) => event.preventDefault());

  // Pounds in the United States, kilos elsewhere, as in the app, unless the address says otherwise.
  const asked = new URLSearchParams(location.search);
  const first = UNITS[asked.get("unit")] ? asked.get("unit") : /-US$/i.test(navigator.language) ? "lb" : "kg";
  without = new Set((asked.get("without") ?? "").split("-").map(Number).filter((plate) => UNITS[first].plates.includes(plate)));
  choose(first);
  weight.value = asked.get("weight") ?? UNITS[first].weight;
  bar.value = asked.get("bar") ?? UNITS[first].bar;
  weight.value = value(weight, UNITS[first].most, UNITS[first].weight);
  bar.value = value(bar, UNITS[first].most, UNITS[first].bar);
  read();
}
