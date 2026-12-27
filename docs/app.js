/* Interactive parts of the report. DATA comes from data.js (written by build_data.py).
   One answer in DATA has short keys:
   c configuration, q question, a graded conclusion, r reference, v verdict, n repetition,
   t full text, i input tokens, h cached input tokens, o output tokens, u cost in USD, s seconds */

const byId = (id) => document.getElementById(id);
const sum = (list, value) => list.reduce((total, item) => total + value(item), 0);
const mean = (list, value) => sum(list, value) / list.length;
const usd = (value, digits = 2) => "USD " + value.toFixed(digits);

/* Create an element. Text is always inserted as text, never as HTML. */
function el(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  node.append(...children);
  return node;
}

const experiment = (number) => DATA.experiments[number - 1];
const isJson = (row) => row.c.includes("JSON");
const allAnswers = DATA.experiments.flatMap((e) => e.answers).filter((row) => row.t);
const luna = allAnswers.filter((row) => row.c.includes("luna"));
const astra = allAnswers.filter((row) => row.c.includes("astra"));

/* ---------------------------------------------------------------- Scores */

/* Cases where the notebooks say that the answer means the same as the reference.
   They are counted only when the reader selects "After reading the answers". */
const READ_AS_EQUAL = [
  { q: "Q11", a: "unknown", why: 'the text says "Answer: No", like the reference, but the last line says "unknown"' },
  { q: "Q15", a: "14", why: 'the text says "Yes", but the last line gives the number 14' },
  { q: "Q17", a: "no", why: '"no, this cannot be concluded" means the same as "unknown"' },
  { q: "Q20", a: "unreadable", why: 'the explanation is correct, but the last line leaves out the word "supply"' },
  { q: "Q23", a: "no", why: 'the text says "not confirmed", which means the same as "unknown"' },
];
let afterReading = false;

const readAsEqual = (row) => row.v !== "agrees" && READ_AS_EQUAL.find((rule) => rule.q === row.q && rule.a === row.a);

function verdict(row, reading = afterReading) {
  return reading && readAsEqual(row) ? "agrees" : row.v;
}

function score(rows, reading = false) {
  const graded = rows.filter((row) => !["review", "not applicable"].includes(verdict(row, reading)));
  const agreed = graded.filter((row) => verdict(row, reading) === "agrees");
  return { agreed: agreed.length, graded: graded.length, text: `${agreed.length}/${graded.length}` };
}

/* "no ×4, unknown ×1" */
function conclusions(rows) {
  const counts = new Map();
  for (const row of rows) counts.set(row.a, (counts.get(row.a) || 0) + 1);
  return [...counts].sort((a, b) => b[1] - a[1]);
}
const conclusionText = (rows) => conclusions(rows).map(([a, n]) => (rows.length > 1 ? `${a} ×${n}` : a)).join(", ");

/* ------------------------------------------------------------------ Tabs */

const tabs = [...document.querySelectorAll('[role="tab"]')];
const panels = [...document.querySelectorAll('[role="tabpanel"]')];

function openFromAddress() {
  const target = byId(location.hash.slice(1)) || panels[0];
  const panel = target.closest('[role="tabpanel"]') || panels[0];
  panels.forEach((p) => (p.hidden = p !== panel));
  for (const tab of tabs) {
    const selected = tab.getAttribute("aria-controls") === panel.id;
    tab.setAttribute("aria-selected", selected);
    tab.tabIndex = selected ? 0 : -1;
    if (selected) tab.parentElement.scrollLeft = tab.offsetLeft - 60;
  }
  if (target === panel) window.scrollTo(0, 0);
  else target.scrollIntoView();
}

tabs.forEach((tab, index) =>
  tab.addEventListener("keydown", (event) => {
    const next = { ArrowRight: index + 1, ArrowLeft: index - 1, Home: 0, End: tabs.length - 1 }[event.key];
    if (next === undefined) {
      if (event.key === " ") { event.preventDefault(); tab.click(); }
      return;
    }
    event.preventDefault();
    const other = tabs[(next + tabs.length) % tabs.length];
    other.focus();
    other.click();
  }));

/* --------------------------------------------------------------- Tooltip */

function addTooltip(node, text) {
  const tooltip = byId("tooltip");
  const show = (x, y) => {
    tooltip.textContent = text;
    tooltip.hidden = false;
    tooltip.style.left = Math.max(8, Math.min(x + 14, innerWidth - tooltip.offsetWidth - 8)) + "px";
    tooltip.style.top = Math.max(8, Math.min(y + 14, innerHeight - tooltip.offsetHeight - 8)) + "px";
  };
  node.tabIndex = 0;
  node.setAttribute("role", "img");
  node.setAttribute("aria-label", text);
  node.addEventListener("pointermove", (event) => show(event.clientX, event.clientY));
  node.addEventListener("focus", () => { const box = node.getBoundingClientRect(); show(box.left, box.bottom); });
  for (const event of ["pointerleave", "blur"]) node.addEventListener(event, () => (tooltip.hidden = true));
}

/* ------------------------------------------------------------------ Bars */

function bar(kind, share, label, tip) {
  const fill = el("i");
  fill.style.width = share * 100 + "%";
  const node = el("div", { class: `bar ${kind}` }, el("div", { class: "track" }, fill), el("span", { class: "value" }, label));
  addTooltip(node, tip);
  return node;
}

function legend(...items) {
  return el("p", { class: "legend" }, ...items.map(([kind, text]) => el("span", {}, el("span", { class: `key ${kind}` }), text)));
}

const NAMES = ["I. Baseline", "II. Meaning", "III. Object or record", "IV. Terms and numbers", "V. Lifecycle", "VI. Changed axioms"];

function drawOverview(prompt) {
  const groups = DATA.experiments.map((e, index) => {
    const rows = e.answers.filter((row) => row.c.includes("luna") && (prompt === "both" || row.c.endsWith(prompt)));
    const bars = [["owl", "Ontology (OWL)", rows.filter((r) => !isJson(r))], ["json", "JSON", rows.filter(isJson)]].map(([kind, name, part]) => {
      if (!part.length) return el("div", { class: "bar none" }, "JSON: not applicable, no axioms to change");
      const s = score(part);
      const review = part.length - s.graded;
      return bar(kind, s.agreed / s.graded, s.text,
        `${name}: ${Math.round((100 * s.agreed) / s.graded)}% agree (${s.text})` + (review ? `\n${review} more need review` : ""));
    });
    return el("div", { class: "bar-group" }, el("a", { class: "name", href: `#experiment-${e.number}` }, NAMES[index]), ...bars);
  });
  byId("overview-chart").replaceChildren(legend(["owl", "Ontology (OWL)"], ["json", "JSON"]), el("div", { class: "bars" }, ...groups));
}

function drawSingleBars(id, items) {
  const largest = Math.max(...items.map((item) => item.value));
  byId(id).replaceChildren(el("div", { class: "bars single" }, ...items.map((item) =>
    el("div", { class: "bar-group" }, el("span", { class: "name" }, item.name),
      bar(item.kind, item.value / largest, item.label, `${item.name}: ${item.tip || item.label}`)))));
}

/* A group of buttons where one is selected */
function onSwitch(group, action) {
  group.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    for (const other of group.querySelectorAll("button")) other.setAttribute("aria-pressed", other === button);
    action(button.dataset.value);
  });
}

/* --------------------------------------------------------- Answer viewer */

function openViewer(title, question, rows) {
  const replies = rows.map((row) => {
    const rule = readAsEqual(row);
    return el("div", { class: "reply" },
      el("h3", {}, `Repetition ${row.n}: ${row.a} (${row.v}${row.v === "review" ? ": the last line cannot be read automatically" : ""})`),
      el("pre", {}, row.t),
      ...(rule ? [el("p", { class: "note" }, `After reading: ${rule.why}.`)] : []),
      el("p", { class: "note" }, `${row.i.toLocaleString("en")} input tokens, of which ${row.h.toLocaleString("en")} from the cache · ` +
        `${row.o.toLocaleString("en")} output tokens · ${usd(row.u, 4)} · ${row.s} s`));
  });
  const prompt = rows[0].c.slice(-2);
  byId("viewer-title").textContent = title;
  byId("viewer-body").replaceChildren(
    el("p", {}, el("strong", {}, question)),
    el("p", {}, `Reference answer: ${rows[0].r}`),
    el("details", {}, el("summary", {}, `Prompt ${prompt}`), el("pre", {}, DATA.prompts[prompt])),
    ...replies);
  byId("viewer").showModal();
  byId("viewer").scrollTop = 0;
}

/* ----------------------------------------------------------- Result grid */

function resultCell(rows, title, question) {
  if (!rows.length) return el("div", { class: "cell plain" }, "not asked");
  if (rows[0].v === "not applicable") return el("div", { class: "cell plain" }, "not applicable");
  if (!rows[0].t) return el("div", { class: "cell plain" }, rows[0].a); // HermiT
  const agreed = rows.filter((row) => verdict(row) === "agrees").length;
  const review = rows.filter((row) => verdict(row) === "review").length;
  const level = agreed === rows.length ? "all" : agreed * 2 > rows.length ? "some" : "most";
  const text = conclusionText(rows) + (review ? ` (${review} to review)` : "");
  const cell = el("button", { class: `cell ${level}`, type: "button", "aria-label": `${title}: ${agreed} of ${rows.length} agree. ${text}. Open the answers` },
    el("b", {}, `${agreed} of ${rows.length}`),
    ...conclusions(rows).map(([a, n]) => el("span", {}, rows.length > 1 ? `${a} ×${n}` : a)),
    ...(review ? [el("span", {}, `(${review} to review)`)] : []));
  cell.addEventListener("click", () => openViewer(title, question, rows));
  return cell;
}

function shortName(configuration) {
  const [, who, file, prompt] = configuration.split(" · ");
  if (who === "HermiT") return `HermiT · ${file}`;
  return `${who === "gpt-6-luna" ? "Luna" : "Astra"} · ${file} · ${prompt}`;
}

function summaryTable(e) {
  const names = [...new Set(e.answers.map((row) => row.c))].sort();
  const body = names.map((name) => {
    const rows = e.answers.filter((row) => row.c === name);
    const s = score(rows, afterReading);
    const cells = [shortName(name), `${s.text} (${Math.round((100 * s.agreed) / s.graded)}%)`];
    if (rows[0].t) {
      const questions = [...new Set(rows.map((row) => row.q))].map((q) => rows.filter((row) => row.q === q));
      const repeated = questions.every((list) => list.length > 1);
      const repeatability = mean(questions, (list) => conclusions(list)[0][1] / list.length);
      cells.push(rows.length - s.graded, repeated ? Math.round(100 * repeatability) + "%" : "1 repetition",
        Math.round(mean(rows, (row) => row.i)).toLocaleString("en"), usd(sum(rows, (row) => row.u), 3));
    } else cells.push("–", "–", "–", "–");
    return el("tr", {}, ...cells.map((text) => el("td", { class: "number" }, String(text))));
  });
  const head = ["Configuration", "Agreement", "Review", "Repeatability", "Mean input tokens", "Estimated cost"];
  return el("details", {}, el("summary", {}, "Agreement, repeatability, tokens and cost for each configuration"),
    el("div", { class: "scroll" }, el("table", {}, el("thead", {}, el("tr", {}, ...head.map((h) => el("th", {}, h)))), el("tbody", {}, ...body))));
}

/* Column names shown inside the cells on small screens. Counted from the right,
   because a cell with rowspan leaves later rows one cell shorter. */
function labelCells(table) {
  const names = [...table.querySelectorAll("th")].map((th) => th.textContent);
  for (const row of table.tBodies[0].rows) {
    [...row.cells].forEach((cell, i) => (cell.dataset.label = names[names.length - row.cells.length + i]));
  }
  return table;
}

const versionQuestion = (q, version) =>
  version === "V3" ? experiment(6).questions[q].replace("tank_001", "entity_047") : experiment(6).questions[q];

/* Experiments I to V: one row per question, one column per configuration */
function standardGrid(e) {
  const names = [...new Set(e.answers.map((row) => row.c))].sort((a, b) => a.includes("astra") - b.includes("astra") || a.localeCompare(b));
  const rows = Object.entries(e.questions).map(([q, question]) => {
    const own = e.answers.filter((row) => row.q === q);
    return el("tr", {}, el("td", { class: "q" }, el("strong", {}, q + " "), question), el("td", { class: "ref" }, own[0].r),
      ...names.map((name) => el("td", {}, resultCell(own.filter((row) => row.c === name), `${q} · ${shortName(name)}`, question))));
  });
  const head = ["Question", "Reference", ...names.map(shortName)];
  return el("table", { class: "grid" }, el("thead", {}, el("tr", {}, ...head.map((h) => el("th", {}, h)))), el("tbody", {}, ...rows));
}

/* Experiment VI: one row per question and prompt, one column per version */
function versionGrid(e) {
  const versions = ["V0", "V1", "V2", "V3", "V4"];
  const rows = [];
  for (const q of Object.keys(e.questions)) {
    for (const who of ["HermiT", "P1", "P2"]) {
      const first = who === "HermiT" ? [el("td", { class: "q", rowspan: 3 }, el("strong", {}, q + " "), e.questions[q])] : [];
      rows.push(el("tr", {}, ...first, el("td", { class: "ref" }, who === "HermiT" ? "HermiT (reference)" : `Luna · ${who}`),
        ...versions.map((v) => {
          const list = e.answers.filter((row) => row.q === q && row.c.includes(v) && (who === "HermiT" ? !row.t : row.c.endsWith(who)));
          return el("td", {}, resultCell(list, `${q} · ${v} · ${who}`, versionQuestion(q, v)));
        })));
    }
  }
  return el("table", { class: "grid" }, el("thead", {}, el("tr", {}, ...["Question", "", ...versions].map((h) => el("th", {}, h)))), el("tbody", {}, ...rows));
}

function drawResults(container) {
  const number = Number(container.dataset.results);
  const e = experiment(number);
  const parts = [el("p", {}, "Each cell shows how many answers agree with the reference, and the conclusions. Select a cell to read the full answers.")];
  if ([2, 3, 4].includes(number)) {
    const button = (value, text) => el("button", { type: "button", "data-value": value, "aria-pressed": String((value === "read") === afterReading) }, text);
    const group = el("div", { class: "switch", role: "group", "aria-label": "Score" }, button("graded", "As graded"), button("read", "After reading the answers"));
    onSwitch(group, (value) => {
      afterReading = value === "read";
      document.querySelectorAll("[data-results]").forEach(drawResults);
      container.querySelector('.switch [aria-pressed="true"]').focus();
    });
    parts.push(group);
    if (afterReading) {
      const used = READ_AS_EQUAL.map((rule) => [rule, e.answers.filter((row) => readAsEqual(row) === rule).length]).filter(([, n]) => n);
      parts.push(el("p", { class: "note" }, "This reading was made after the grading and is not the official score. It also counts these answers as agreement: " +
        used.map(([rule, n]) => `${rule.q}, ${n} ${n > 1 ? "answers" : "answer"}: ${rule.why}`).join("; ") + "."));
    }
  }
  parts.push(legend(["all", "All agree"], ["some", "More than half agree"], ["most", "Half or fewer agree*"]),
    el("p", { class: "note" }, "* Red means that the answers differ from the reference, not that they are always wrong."),
    el("div", { class: "scroll" }, labelCells(number === 6 ? versionGrid(e) : standardGrid(e))), summaryTable(e));
  container.replaceChildren(...parts);
}

/* --------------------------------------------------- Figures of the tabs */

function drawRecords() {
  const size = 26, step = 32;
  let shapes = "";
  for (let i = 0; i < 26; i++) {
    const x = 14 + i * step + (i >= 19 ? 26 : 0);
    const linked = i < 19;
    shapes += `<rect class="record ${linked ? "" : "free"}" x="${x}" y="40" width="${size}" height="${size}" rx="3"/>`;
    if (linked) shapes += `<g class="link"><path d="M${x + 13} 69V106"/></g><circle class="tank" cx="${x + 13}" cy="121" r="13"/>`;
  }
  byId("records-figure").innerHTML = `<svg class="diagram" style="max-width:none;min-width:760px" viewBox="0 0 890 175" role="img"
    aria-label="26 tank records. 19 are linked to a tank, 7 are not linked.">
    <text x="14" y="24">19 numbered records</text><text x="648" y="24">7 records without a number</text>${shapes}
    <text x="14" y="162">19 tanks</text><text x="648" y="126">no tank is linked</text></svg>`;
}

const DISJOINT = ["add", '  <rdfs:subClassOf>\n    <owl:Class>\n      <owl:complementOf rdf:resource="#MaterialObject"/>\n    </owl:Class>\n  </rdfs:subClassOf>'];
const VERSIONS = {
  V0: { title: "The original ontology", text: "The starting point. Tank 1 is stated to be a tank. Nothing says whether it is a material object.", diff: [] },
  V1: { title: "The type of Tank 1 is removed", text: "The class can still be inferred: everything with the relationship partOfShip is a tank (its domain).",
    diff: [["cut", '  <rdf:type rdf:resource="#Tank"/>']] },
  V2: { title: "New rule: a space is never a material object", text: "The two classes become disjoint (nothing can belong to both). The answer to Q31 should change from unknown to no.",
    diff: [["", "In the class Space:"], DISJOINT] },
  V3: { title: "V1 with a neutral name", text: "The name, the label and the link from the tank record are removed, so the name can no longer give the answer.",
    diff: [["cut", '  <rdf:type rdf:resource="#Tank"/>'], ["cut", '<owl:NamedIndividual rdf:about="...#tank_001">'], ["add", '<owl:NamedIndividual rdf:about="...#entity_047">'],
      ["cut", "  <rdfs:label ...>Tank 1</rdfs:label>"], ["cut", '  <aboutPhysical rdf:resource="...#tank_001"/>']] },
  V4: { title: "V2 with a contradiction", text: "Tank 1 is also declared a material object, which breaks the new rule. The ontology is no longer consistent.",
    diff: [["", "In the class Space:"], DISJOINT, ["", "In tank_001:"], ["add", '  <rdf:type rdf:resource="#MaterialObject"/>']] },
};

function drawVersion(version) {
  const { title, text, diff } = VERSIONS[version];
  const lines = diff.flatMap(([kind, code]) => code.split("\n").map((line) =>
    el("span", { class: { add: "added", cut: "removed" }[kind] || "" }, `${{ add: "+ ", cut: "- " }[kind] || ""}${line}\n`)));
  const rows = ["Q30", "Q31", "Q32"].map((q) => {
    const list = experiment(6).answers.filter((row) => row.q === q && row.c.includes(version));
    const cell = (part, who) => el("td", {}, resultCell(part, `${q} · ${version} · ${who}`, versionQuestion(q, version)));
    const label = { Q30: "Q30 Which class?", Q31: "Q31 A material object?", Q32: "Q32 Is it consistent?" }[q];
    return el("tr", {}, el("td", { class: "q" }, label), cell(list.filter((row) => !row.t), "HermiT"),
      ...["P1", "P2"].map((prompt) => cell(list.filter((row) => row.c.endsWith(prompt)), prompt)));
  });
  byId("version-figure").replaceChildren(el("div", { class: "versions" },
    el("div", {}, el("h3", {}, `${version}: ${title}`), el("p", {}, text),
      diff.length ? el("pre", {}, ...lines) : el("p", { class: "note" }, "No change.")),
    el("div", { class: "scroll" }, labelCells(el("table", { class: "grid" },
      el("thead", {}, el("tr", {}, ...["Question", "HermiT", "Luna · P1", "Luna · P2"].map((h) => el("th", {}, h)))), el("tbody", {}, ...rows))))));
}

/* ------------------------------------------------------- Cost calculator */

/* USD per million tokens (OpenAI list prices, 23 December 2026). Input that is not
   cached was charged at the "cache write" price in the saved calls. */
const PRICES = { "gpt-6.3-astra": { input: 10, cached: 0.4, output: 40 }, "gpt-6-luna": { input: 0.125, cached: 0.01, output: 0.5 } };

function drawCost() {
  const count = (id) => Math.max(1, Math.floor(Number(byId(id).value)) || 1);
  const calls = count("cost-questions") * count("cost-prompts") * count("cost-repetitions");
  const rows = luna.filter((row) => isJson(row) === (byId("cost-file").value === "JSON"));
  const input = mean(rows, (row) => row.i);
  const cachedShare = sum(rows, (row) => row.h) / sum(rows, (row) => row.i);
  const price = PRICES[byId("cost-model").value];
  const perCall = (share) => (input * ((1 - share) * price.input + share * price.cached) + mean(rows, (row) => row.o) * price.output) / 1e6;
  const show = (value) => usd(value, value < 1 ? 3 : 2);
  byId("cost-result").replaceChildren(`${calls.toLocaleString("en")} calls: about `, el("strong", {}, show(calls * perCall(0))),
    " without cache, ", el("strong", {}, show(calls * perCall(cachedShare))), " with cache.");
}

/* ------------------------------------------- Tokens and cost (Summary tab) */

function drawCostSummary() {
  const cost = (rows) => sum(rows, (row) => row.u);
  const input = (rows) => sum(rows, (row) => row.i);
  const output = (rows) => sum(rows, (row) => row.o);
  const owl = (rows) => rows.filter((row) => !isJson(row));
  const json = (rows) => rows.filter(isJson);
  const percent = (share, digits = 0) => (100 * share).toFixed(digits) + "%";
  const lunaIn = (...numbers) => numbers.flatMap((n) => experiment(n).answers.filter((row) => luna.includes(row)));

  const both = lunaIn(1, 2, 3, 4, 5); // Experiment VI has no JSON test
  const useful = lunaIn(2, 3), other = lunaIn(1, 4, 5);
  const extra = (rows) => usd(cost(owl(rows)) - cost(json(rows)));
  const price = PRICES["gpt-6-luna"];
  const facts = {
    total: usd(cost(allAnswers)), calls: allAnswers.length,
    inputShare: percent(input(allAnswers) / (input(allAnswers) + output(allAnswers)), 1),
    tokenRatio: Math.round(input(owl(both)) / input(json(both))), costRatio: Math.round(cost(owl(both)) / cost(json(both))),
    pairedOwl: usd(cost(owl(both))), pairedJson: usd(cost(json(both))),
    moreAgreed: score(owl(useful)).agreed - score(json(useful)).agreed, extraUseful: extra(useful), extraOther: extra(other),
    astraCalls: astra.length, astraTokens: percent(input(astra) / input(allAnswers), 1), astraShare: percent(cost(astra) / cost(allAnswers)),
    cachedShare: percent(sum(luna, (row) => row.h) / input(luna)), lunaCalls: luna.length, luna: usd(cost(luna)),
    lunaNoCache: usd((input(luna) * price.input + output(luna) * price.output) / 1e6),
  };
  for (const node of document.querySelectorAll("[data-cost]")) node.textContent = facts[node.dataset.cost];

  drawSingleBars("total-cost-chart", [
    ["GPT-6.3 Astra, OWL database", astra, "owl"], ["GPT-6 Luna, OWL database", owl(luna), "owl"], ["GPT-6 Luna, JSON database", json(luna), "json"],
  ].map(([name, rows, kind]) => ({ name: `${name} (${rows.length} calls)`, value: cost(rows), label: usd(cost(rows)), kind })));

  const million = (value) => (value / 1e6).toFixed(2) + " M";
  const cells = (value, rows) => [owl(rows), json(rows)].map((part) => (part.length ? value(part) : "–"));
  const line = (name, rows, link) => el("tr", {}, el("td", {}, link ? el("a", { href: link }, name) : el("strong", {}, name)),
    ...[rows.length, ...cells((part) => million(input(part)), rows), ...cells((part) => output(part).toLocaleString("en"), rows),
      ...cells((part) => usd(cost(part)), rows)].map((text) => el("td", { class: "number" }, text)));
  byId("cost-table").append(el("table", { class: "stack" },
    el("thead", {}, el("tr", {}, ...["Experiment", "Calls", "Input tokens, OWL", "Input tokens, JSON", "Output tokens, OWL", "Output tokens, JSON",
      "Cost, OWL", "Cost, JSON"].map((h) => el("th", {}, h)))),
    el("tbody", {}, ...NAMES.map((name, i) => line(name, lunaIn(i + 1), `#experiment-${i + 1}`)),
      line("I to VI, GPT-6 Luna", luna), line("I. Baseline, GPT-6.3 Astra", astra), line("Total", allAnswers))));
}

/* ----------------------------------------------------------------- Start */

byId("fig-questions").textContent = sum(DATA.experiments, (e) => Object.keys(e.questions).length);
byId("fig-luna").textContent = luna.length;
byId("fig-astra").textContent = astra.length;
// Same experiments for both files: Experiment VI has no JSON test
const paired = luna.filter((row) => !/V\d/.test(row.c));
byId("fig-ratio").textContent = Math.round(mean(paired.filter((r) => !isJson(r)), (r) => r.i) / mean(paired.filter(isJson), (r) => r.i));

for (const cell of document.querySelectorAll("[data-score]")) {
  const [number, file] = cell.dataset.score.split(" ");
  cell.textContent = score(experiment(number).answers.filter((row) => row.c.includes("luna") && isJson(row) === (file === "JSON"))).text;
}
for (const prompt of ["P1", "P2"]) byId("prompt-" + prompt).textContent = DATA.prompts[prompt];

/* Links point to a fixed commit, so they always open the version used in the experiments.
   If an input file changes and the experiments are run again, update the commit here. */
const GITHUB = "https://github.com/icarofonseca/ontoloship/blob/";
const DATABASES = "4eaa07cd9572967a25e6c5f4297f7d7b09f20160";
const VERSION_FILES = "1ebd4c4d3aab41cd98d7db05e44186d69c5a4717";
const versionFile = (version) => [`OWL database, ${version}`, "VI", VERSION_FILES, `Onthology_Verification/Experiment_Six/versions/gunnerus_${version}.owl`];
const INPUTS = [
  ["JSON database", "I to V", DATABASES, "database/gunnerus_metadata.json"],
  ["OWL database", "I to V, and VI as V0", DATABASES, "gunnerus.owl"],
  ...["V1", "V2", "V3", "V4"].map(versionFile),
];
byId("inputs").append(el("table", { class: "stack" },
  el("thead", {}, el("tr", {}, ...["Input", "Experiments", "File on GitHub"].map((h) => el("th", {}, h)))),
  el("tbody", {}, ...INPUTS.map(([name, used, commit, path]) => el("tr", {},
    el("td", {}, name), el("td", {}, used),
    el("td", {}, el("a", { href: `${GITHUB}${commit}/${path}` }, path.split("/").pop())))))));

const baseline = luna.filter((row) => row.h === 0 && experiment(1).answers.includes(row));
const callCost = {
  astra: mean(astra, (row) => row.u), luna: mean(baseline.filter((row) => !isJson(row)), (row) => row.u),
  lunaJson: mean(baseline.filter(isJson), (row) => row.u),
};
drawSingleBars("cost-chart", [
  { name: "GPT-6.3 Astra, OWL database", value: callCost.astra, label: usd(callCost.astra), kind: "owl" },
  { name: "GPT-6 Luna, OWL database", value: callCost.luna, label: usd(callCost.luna, 3), kind: "owl" },
  { name: "GPT-6 Luna, JSON database", value: callCost.lunaJson, label: usd(callCost.lunaJson, 3), kind: "json" },
]);
byId("astra-factor").textContent = Math.round(callCost.astra / callCost.luna);
byId("astra-total").textContent = usd(sum(astra, (row) => row.u));
byId("luna-total").textContent = usd(sum(luna, (row) => row.u));
byId("luna-count").textContent = luna.length;

/* Section 8 of the experiments document */
drawSingleBars("fuel-chart", [
  ['Content is exactly "Fuel oil"', 31.6], ["Numbered tanks with SFI code 703", 36.0], ["SFI 703 without the optional tank", 54.8],
  ["Total reported on the drawing (Q21)", 60.2], ["Sum of all SFI 703 records (Q22)", 62.8],
].map(([name, value]) => ({ name, value, label: value.toFixed(1) + " m³", kind: /Q\d/.test(name) ? "owl" : "quiet" })));

drawRecords();
drawOverview("both");
onSwitch(byId("prompt-switch"), drawOverview);
document.querySelectorAll("[data-results]").forEach(drawResults);

byId("version-switch").append(...Object.keys(VERSIONS).map((v) => el("button", { type: "button", "data-value": v, "aria-pressed": String(v === "V2") }, v)));
onSwitch(byId("version-switch"), drawVersion);
drawVersion("V2");

drawCostSummary();
byId("cost-form").addEventListener("input", drawCost);
byId("cost-form").addEventListener("submit", (event) => event.preventDefault());
drawCost();

byId("viewer-close").addEventListener("click", () => byId("viewer").close());
byId("viewer").addEventListener("click", (event) => { if (event.target === byId("viewer")) byId("viewer").close(); });

document.querySelectorAll(".stack").forEach(labelCells);

window.addEventListener("hashchange", openFromAddress);
openFromAddress();
