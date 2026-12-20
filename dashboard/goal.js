/* SDG 16 dashboard. Every figure shown comes from data.js, which src/build.py writes. */
(function () {
  "use strict";
  const { el, lineChart, bars, choices, countryList, dates } = window.SDGKit;
  const D = window.SDG_DATA, H = D.head;
  const $ = (id) => document.getElementById(id);
  const one = (v) => v.toFixed(1);
  const names = Object.fromEntries(Object.entries(D.regions).map(([k, r]) => [k, r.name]));

  $("finding").replaceChildren("Sub-Saharan Africa has the second highest homicide rate of any region, yet ",
    el("b", {}, `${H.africa_missing} of its ${H.africa_countries} countries have no figure for ${H.recent_from} or later`), ".");

  /* Africa as tiles. One line per row: the first column, then the countries. */
  const ROWS = [[3, "MAR DZA TUN LBY EGY"], [2, "MRT MLI BFA NER TCD SDN ERI DJI"], [0, "GMB SEN GIN CIV GHA NGA CAF SSD ETH SOM"],
    [1, "GNB SLE LBR TGO BEN CMR COD UGA KEN"], [4, "STP GNQ GAB COG RWA TZA SYC"], [6, "AGO ZMB BDI MWI COM"], [6, "NAM BWA ZWE MOZ MDG"], [7, "ZAF LSO SWZ MUS"]];
  const PLACE = { CPV: [1, 0] };
  ROWS.forEach(([first, list], r) => list.split(" ").forEach((iso, i) => { PLACE[iso] = [r, first + i]; }));
  const codes = Object.keys(PLACE).sort((a, b) => PLACE[a][0] - PLACE[b][0] || PLACE[a][1] - PLACE[b][1]);
  const buttons = {};
  let shown = false;
  const age = (iso) => { const y = D.countries[iso].last; return !y ? "none" : y >= H.recent_from ? "new" : y >= 2015 ? "mid" : "old"; };
  const words = (iso) => { const c = D.countries[iso]; return c.last ? `latest figure ${c.last}` : "no figure since 1990"; };
  function step(iso, key) {
    const d = { ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1] }[key];
    if (!d) return false;
    const here = PLACE[iso], far = (k) => Math.abs(PLACE[k][0] - here[0]) * 20 + Math.abs(PLACE[k][1] - here[1]);
    const ahead = codes.filter((k) => { const p = PLACE[k]; return d[0] ? (p[0] - here[0]) * d[0] > 0 : p[0] === here[0] && (p[1] - here[1]) * d[1] > 0; });
    if (ahead.length) {
      const next = ahead.reduce((x, y) => (far(y) < far(x) ? y : x));
      for (const b of Object.values(buttons)) b.tabIndex = -1;
      buttons[next].tabIndex = 0; buttons[next].focus();
    }
    return true;
  }
  for (const iso of codes) {
    const b = el("button", { type: "button", class: "wait", tabindex: iso === "KEN" ? 0 : -1, style: `grid-row:${PLACE[iso][0] + 1};grid-column:${PLACE[iso][1] + 1}`, "aria-label": D.countries[iso].name }, iso);
    const tell = () => { if (shown) $("tile-says").replaceChildren(el("b", {}, D.countries[iso].name), `: ${words(iso)}.`); };
    b.addEventListener("click", () => { tell(); if (shown) { first.value = iso; draw(); } });
    b.addEventListener("pointerenter", tell); b.addEventListener("focus", tell);
    b.addEventListener("keydown", (e) => { if (step(iso, e.key)) e.preventDefault(); });
    buttons[iso] = b; $("tiles").append(b);
  }

  const slider = $("guess");
  slider.addEventListener("input", () => { $("guess-out").textContent = `${slider.value} of ${H.africa_countries}`; });
  $("check").addEventListener("click", () => {
    shown = true;
    for (const iso of codes) { buttons[iso].className = age(iso); buttons[iso].setAttribute("aria-label", `${D.countries[iso].name}: ${words(iso)}`); }
    $("tile-key").hidden = false;
    $("tile-says").textContent = "Choose a country on the map to see its latest figure.";
    $("answer").replaceChildren(Math.abs(slider.value - H.africa_recent) <= 2 ? "Very close. " : `You said ${slider.value}. `,
      el("b", {}, `It is ${H.africa_recent} of ${H.africa_countries}.`), ` ${H.africa_never} have had no figure at all since 1990. The map also shows North Africa and Djibouti, which the World Bank counts in another region.`);
  });

  /* Two countries over time */
  const first = $("first"), second = $("second");
  for (const s of [first, second]) countryList(s, D.countries, names, () => true);
  let lines;
  function draw() {
    const ids = first.value === second.value ? [first.value] : [first.value, second.value];
    $("says").replaceChildren(...ids.map((id) => {
      const c = D.countries[id], s = c.s.all || [], e = s[s.length - 1];
      return el("span", {}, el("b", {}, c.name), s.length ? `: ${one(e[1])} per 100,000 people in ${e[0]}, from ${s.length} yearly ${s.length === 1 ? "figure" : "figures"} since 1990.` : ": no figure since 1990.");
    }));
    const series = [...ids.map((id, i) => ({ name: D.countries[id].name, colour: i ? "var(--c2)" : "var(--c1)", values: D.countries[id].s.all || [], dots: true })),
      { name: "World", colour: "var(--c3)", values: D.regions.WLD.s.all }];
    const view = { series, from: 1990, to: H.region_year, height: 330, format: one, max: Math.max(...series.flatMap((s) => s.values.map((v) => v[1]))),
      label: `Homicides per 100,000 people a year: ${series.map((s) => s.name).join(", ")}. Dots are years with a figure.` };
    if (lines) lines.update(view); else lines = lineChart($("lines"), view);
  }
  first.value = "KEN"; second.value = "ZAF";
  first.addEventListener("change", draw); second.addEventListener("change", draw); draw();

  /* Which regions report? */
  bars($("coverage"), { max: 100, rows: Object.entries(D.coverage).map(([id, [all, recent]]) => ({ id, all, recent, share: (100 * recent) / all })).sort((a, b) => a.share - b.share)
    .map((r) => ({ name: names[r.id], strong: r.id === "SSF", values: [{ value: r.share, text: `${r.recent} of ${r.all}`, colour: "var(--c1)" }] })) });

  /* Biggest rises and falls */
  (function () {
    const rows = Object.entries(D.moves).map(([id, [from, to, a, b]]) => ({ name: `${D.countries[id].name}, ${from}–${to}`, d: b - a, text: `${one(a)} to ${one(b)}` }));
    const list = (sign, colour) => rows.filter((r) => r.d * sign > 0).sort((a, b) => sign * (b.d - a.d)).slice(0, 8)
      .map((r) => ({ name: r.name, values: [{ value: Math.abs(r.d), text: r.text, colour }] }));
    const up = list(1, "var(--c4)"), down = list(-1, "var(--c3)"), max = Math.max(...[...up, ...down].map((r) => r.values[0].value));
    bars($("up"), { rows: up, max }); bars($("down"), { rows: down, max });
  })();

  /* Men and women */
  bars($("sexes"), { rows: Object.entries(D.sexes).sort((a, b) => b[1][0] - a[1][0]).map(([id, [men, women]]) => ({ name: names[id], strong: id === "SSF",
    values: [{ value: men, text: `${one(men)} men`, colour: "var(--c3)" }, { value: women, text: `${one(women)} women`, colour: "var(--c2)" }] })) });

  $("dates").textContent = dates(D.sources);
})();
