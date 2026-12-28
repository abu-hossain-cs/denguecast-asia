"use strict";
let data,
  mode = "MY-week",
  lead = 4,
  selected = 1,
  zoom = 1,
  sortRisk = true;
const $ = (id) => document.getElementById(id),
  pages = {
    overview: "Overview",
    area: "Area detail",
    drivers: "Drivers",
    track: "Track record",
    methods: "Methods",
  };
const modes = {
  "MY-week": "Malaysia · weekly",
  "MY-month": "Malaysia · monthly",
  "BD-month": "Bangladesh · monthly",
};
const titles = {
  overview: "Risk overview",
  area: "Area detail",
  drivers: "Forecast drivers",
  track: "Track record",
  methods: "Methods & data",
};
const pct = (x) => (100 * x).toFixed(1) + "%",
  one = (x) => Number(x).toFixed(1),
  fmt = (s) =>
    new Date(s + "T12:00:00Z").toLocaleDateString("en-GB", {
      day: "numeric",
      month: "short",
      year: "numeric",
      timeZone: "UTC",
    });
const weekly = () => mode.endsWith("week"),
  steps = () => (weekly() ? [1, 2, 4, 8] : [1, 2]),
  unit = () => (weekly() ? "week" : "month"),
  label = (x) => x + " " + unit() + (x === 1 ? "" : "s");
const task = (n = lead) => data.tasks[mode + "-" + n],
  place = (n = lead) => task(n).areas[selected],
  view = () =>
    Object.keys(pages).includes(location.hash.slice(1))
      ? location.hash.slice(1)
      : "overview";
const palette = [
    "#d6eed7",
    "#9edbc4",
    "#58bda8",
    "#218d85",
    "#096264",
    "#153d55",
  ],
  thresholds = [0.03, 0.06, 0.1, 0.2, 0.5];
const grade = (p) => thresholds.filter((v) => p >= v).length;
const rows = (a, b) =>
  '<div class="line"><span>' + a + "</span><b>" + b + "</b></div>";
const tag = (t) => '<span class="tag">' + t + "</span>",
  chip = (c, t) =>
    '<span><i class="chip" style="background:' + c + '"></i>' + t + "</span>";
const opt = (v, t, b) =>
  '<option value="' + v + '" ' + (b ? "selected" : "") + ">" + t + "</option>";
const point = (x, y) => x + "," + y;
function header() {
  const page = view(),
    r = place();
  $("tabs").innerHTML = Object.entries(pages)
    .map(
      ([id, name]) =>
        '<a href="#' +
        id +
        '" class="' +
        (id === page ? "on" : "") +
        '" ' +
        (id === page ? 'aria-current="page"' : "") +
        ">" +
        name +
        "</a>",
    )
    .join("");
  $("top").innerHTML =
    '<div class="toolbar"><div><h1>' +
    titles[page] +
    "</h1><p>" +
    (page === "methods"
      ? "Study design and limits of this fictional demonstration."
      : "Simulated issue on " + fmt(r.issue) + " · Target ends " + fmt(r.end)) +
    "</p></div>" +
    (page === "methods"
      ? ""
      : '<div class="controls"><label><span>Reporting format</span><select id="mode">' +
        Object.entries(modes)
          .map(([v, n]) => opt(v, n, v === mode))
          .join("") +
        "</select></label>" +
        (["area", "drivers"].includes(page)
          ? '<label><span>Fictional area</span><select id="area">' +
            task()
              .areas.map((a, i) => opt(i, a.name, i === selected))
              .join("") +
            "</select></label>"
          : "") +
        '<div><div class="label">Lead time in ' +
        unit() +
        's</div><div class="segment">' +
        steps()
          .map(
            (h) =>
              '<button data-lead="' +
              h +
              '" aria-label="' +
              label(h) +
              ' ahead" aria-pressed="' +
              (h === lead) +
              '" class="' +
              (h === lead ? "active" : "") +
              '">' +
              h +
              "</button>",
          )
          .join("") +
        "</div></div></div>") +
    "</div>";
}
const border = [
  "M132 136L110 123 130 109 119 100 148 82 166 85 182 70 204 77 230 67 246 74 268 53 302 58 326 43 339 67 323 95 337 118 302 139 289 158 251 151 233 167 191 153 177 171 138 162 123 147Z",
  "M326 43L346 39 362 53 383 43 401 58 425 54 439 72 462 84 481 81 497 98 475 121 492 141 462 155 442 149 413 173 387 161 353 176 318 156 289 158 302 139 337 118 323 95 339 67Z",
  "M497 98L527 93 550 110 543 126 567 130 580 150 607 155 613 169 646 186 635 203 616 202 620 218 593 235 596 251 554 239 529 247 486 217 461 219 443 190 413 173 442 149 462 155 492 141 475 121Z",
  "M138 162L177 171 191 153 233 167 251 151 289 158 308 190 283 212 296 236 261 255 239 246 216 264 191 255 182 277 159 265 147 279 129 258 103 254 83 230 94 219 72 199 94 194 107 174 125 179Z",
  "M289 158L318 156 353 176 387 161 413 173 443 190 461 219 440 249 424 247 395 272 391 299 368 307 353 330 325 319 315 335 301 317 277 315 255 287 261 255 296 236 283 212 308 190Z",
  "M461 219L486 217 529 247 554 239 596 251 583 264 601 276 578 291 560 293 547 316 522 312 503 332 472 338 458 320 430 329 405 307 391 299 395 272 424 247 440 249Z",
];
const islands = [
  "M107 103l-19 6 13 8 11-7Z",
  "M380 28l10-10 21 12-21 3Z",
  "M648 157l16-6 9 17-22 3Z M663 217l16 10-17 8Z",
  "M52 218l-13 6 10 20 16-11Z M100 265l9 13-15-4Z",
  "M256 329l7 16 23-10Z",
  "M504 347l20 1 5 12-32-2Z M551 332l15-6 6 10-15 4Z",
];
const centres = [
  [227, 110],
  [398, 107],
  [539, 178],
  [186, 214],
  [365, 224],
  [492, 279],
];
function map() {
  const a = task().areas;
  const shape = (i) => border[i] + " " + islands[i];
  const region = (r, i) =>
    '<g class="region" role="button" aria-pressed="' +
    (i === selected) +
    '" aria-label="' +
    r.name +
    ", " +
    pct(r.prob) +
    '" tabindex="0" data-zone="' +
    i +
    '"><path class="land" d="' +
    shape(i) +
    '" fill="' +
    palette[grade(r.prob)] +
    '" stroke="white" stroke-width="2.7" stroke-linejoin="round"/><title>' +
    r.name +
    " · " +
    pct(r.prob) +
    "</title></g>";
  const names = a
    .map(
      (r, i) =>
        '<text x="' +
        centres[i][0] +
        '" y="' +
        (centres[i][1] - 4) +
        '" font-size="14.5" font-weight="600" text-anchor="middle" fill="' +
        (grade(r.prob) >= 3 ? "#fff" : "#103d3e") +
        '">' +
        r.name +
        '<tspan x="' +
        centres[i][0] +
        '" dy="22" font-size="18" font-weight="700">' +
        pct(r.prob) +
        "</tspan></text>",
    )
    .join("");
  return (
    '<section class="card map"><div class="row maphead"><div><h2>Alert probability</h2><p class="muted">Select an area to inspect its forecast.</p></div>' +
    tag("6 fictional areas") +
    '</div><div class="mapview"><svg aria-label="Fictional archipelago, probability of exceeding the historical threshold" viewBox="0 0 710 384"><defs><pattern id="grid" width="54" height="54" patternUnits="userSpaceOnUse"><path d="M0 54V0H54" fill="none" stroke="#9abec2" stroke-width=".75" opacity=".5"/></pattern><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="#fff" stroke-width=".7" opacity=".15"/></pattern></defs><rect x="-350" y="-350" width="1600" height="1200" fill="url(#grid)"/><g transform="translate(355 192) scale(' +
    zoom +
    ") translate(" +
    (-355 - (centres[selected][0] - 355) * (1 - 1 / zoom)) +
    " " +
    (-192 - (centres[selected][1] - 192) * (1 - 1 / zoom)) +
    ')"><g stroke-linejoin="round">' +
    [29, 16, 7]
      .map(
        (v, i) =>
          '<path d="' +
          border.join(" ") +
          '" stroke="' +
          ["#d4e9e9", "#c7e3e3", "#acd6d5"][i] +
          '" stroke-width="' +
          v +
          '" fill="none"/>',
      )
      .join("") +
    "</g>" +
    a.map(region).join("") +
    '<g pointer-events="none"><path d="' +
    shape(selected) +
    '" fill="url(#hatch)" stroke="white" stroke-width="7" stroke-linejoin="round"/><path d="' +
    shape(selected) +
    '" stroke="#10393c" stroke-width="3.5" fill="none" stroke-linejoin="round"/>' +
    names +
    '</g></g></svg><div class="compass">N<svg width="19" height="26" viewBox="0 0 20 26"><path fill="#315e61" d="M10 1L1 24 10 19Z"/><path fill="#91b6b4" d="M10 1L19 24 10 19Z"/></svg></div><div class="tools"><button class="tool" data-zoom="1" aria-label="Zoom in">+</button><button class="tool" data-zoom="-1" aria-label="Zoom out">−</button><button class="tool" data-zoom="0" aria-label="Reset map">↺</button></div><div class="mapnote">Illustrative geography</div></div><div class="legend">' +
    ["&lt;3%", "3–6%", "6–10%", "10–20%", "20–50%", "≥50%"]
      .map((s, i) => chip(palette[i], s))
      .join("") +
    "</div></section>"
  );
}
function chart(detail = false) {
  const h = place().history,
    future = steps().map((k) => [k, ...place(k).quantiles]);
  const W = detail ? 665 : 400,
    H = detail ? 275 : 162,
    Y = H - 26,
    x = (i) => 31 + (i * (W - 53)) / (11 + steps().at(-1));
  const max =
      Math.ceil(
        (Math.max(...h, ...future.map((f) => f[5]), place().threshold) * 1.14) /
          10,
      ) * 10,
    y = (n) => Y - ((Y - 9) * n) / max;
  const pts = h.map((v, i) => (v === null ? null : [i, v])).filter(Boolean);
  const last = pts.at(-1),
    knot = point(x(last[0]), y(last[1]));
  const xy = (r, k) => point(x(11 + r[0]), y(r[k]));
  const fan = (l, u, c) =>
    '<polygon points="' +
    [
      knot,
      ...future.map((r) => xy(r, l)),
      ...future
        .slice()
        .reverse()
        .map((r) => xy(r, u)),
    ].join(" ") +
    '" fill="' +
    c +
    '"/>';
  const txt = (a, b, v, align = "middle") =>
    '<text font-size="11" fill="#587277" x="' +
    a +
    '" y="' +
    b +
    '" text-anchor="' +
    align +
    '">' +
    v +
    "</text>";
  const ref = [0, max / 2, max]
    .map(
      (v) =>
        '<path d="M31 ' +
        y(v) +
        "H" +
        (W - 14) +
        '" stroke="#e1eae7"/>' +
        txt(24, y(v) + 4, v, "end"),
    )
    .join("");
  const ticks =
    [0, 4, 8].map((i) => txt(x(i), H - 6, "−" + (11 - i))).join("") +
    txt(x(11), H - 6, "Issue") +
    steps()
      .filter((i) => i !== 1 || !weekly())
      .map((i) => txt(x(11 + i), H - 6, "+" + i))
      .join("");
  return (
    '<svg class="chart" role="img" aria-label="Simulated reports and future quantiles, horizontal scale in ' +
    unit() +
    's" viewBox="0 0 ' +
    W +
    " " +
    H +
    '">' +
    ref +
    fan(1, 5, "#d9eee8") +
    fan(2, 4, "#90d6c1") +
    '<path d="M31 ' +
    y(place().threshold) +
    "H" +
    (W - 14) +
    '" stroke="#a26328" stroke-dasharray="3 4"/><path d="M' +
    x(11) +
    " 9V" +
    Y +
    '" stroke="#7e9696" stroke-dasharray="3 4"/><polyline points="' +
    pts.map(([i, v]) => point(x(i), y(v))).join(" ") +
    '" stroke="#183e49" stroke-width="2.4" stroke-linejoin="round" fill="none"/><polyline points="' +
    knot +
    " " +
    future.map((f) => xy(f, 3)).join(" ") +
    '" stroke="#006856" stroke-width="2.2" stroke-dasharray="5 3" fill="none"/>' +
    future
      .map(
        (f) =>
          '<circle cx="' +
          x(11 + f[0]) +
          '" cy="' +
          y(f[3]) +
          '" r="' +
          (lead === f[0] ? 5 : 2.8) +
          '" stroke="white" fill="#006856"><title>' +
          label(f[0]) +
          " · " +
          one(f[3]) +
          "</title></circle>",
      )
      .join("") +
    ticks +
    '</svg><div class="keys">' +
    chip("#183e49", "Reported") +
    chip("#006856", "Median") +
    chip("#90d6c1", "50%") +
    chip("#d9eee8", "90%") +
    chip("#a26328", "Threshold") +
    "</div>"
  );
}
function stats(r) {
  return (
    '<div class="stats"><div><span class="label">Alert probability</span><strong class="num">' +
    pct(r.prob) +
    "</strong><small>" +
    (r.prob >= 0.5 ? "Meets" : "Below") +
    ' 50% trigger</small></div><div><span class="label">Median count</span><strong class="num">' +
    one(r.quantiles[2]) +
    "</strong><small>90% range " +
    Math.floor(r.quantiles[0]) +
    "–" +
    Math.ceil(r.quantiles[4]) +
    "</small></div></div>"
  );
}
function areaTable() {
  let a = task()
    .areas.map((r, i) => [r, i])
    .sort(([r], [s]) =>
      sortRisk ? s.prob - r.prob : r.name.localeCompare(s.name),
    );
  return (
    '<section class="card gap"><div class="row maphead"><h2>All areas</h2><button class="sort" id="sort">Sort by ' +
    (sortRisk ? "name A–Z" : "probability ↓") +
    '</button></div><div class="tabwrap"><table><thead><tr><th>Fictional area</th><th>Alert probability</th><th>Median</th><th>50% interval</th><th>90% interval</th><th>Threshold</th></tr></thead><tbody>' +
    a
      .map(
        ([r, i]) =>
          '<tr class="' +
          (selected === i ? "current" : "") +
          '"><td><button data-open="' +
          i +
          '">' +
          r.name +
          ' ↗</button></td><td><span class="prob"><span class="bar"><i style="width:' +
          r.prob * 100 +
          '%"></i></span>' +
          pct(r.prob) +
          "</span></td><td>" +
          one(r.quantiles[2]) +
          "</td><td>" +
          one(r.quantiles[1]) +
          " – " +
          one(r.quantiles[3]) +
          "</td><td>" +
          one(r.quantiles[0]) +
          " – " +
          one(r.quantiles[4]) +
          "</td><td>" +
          one(r.threshold) +
          "</td></tr>",
      )
      .join("") +
    "</tbody></table></div></section>"
  );
}
function overview() {
  const r = place();
  return (
    '<div class="layout">' +
    map() +
    '<section class="card pad side"><div class="row"><div><span class="eyebrow">Selected area</span><h2>' +
    r.name +
    "</h2></div>" +
    tag(label(lead) + " ahead") +
    "</div>" +
    stats(r) +
    "<div><h3>Reported & forecast counts</h3>" +
    chart() +
    '</div><a class="btn" href="#area">Explore area <span>→</span></a></section></div>' +
    areaTable()
  );
}
function detail() {
  const r = place();
  return (
    '<div class="layout"><section class="card pad"><span class="eyebrow">Fictional reports · ' +
    unit() +
    "s from issue</span><h2>" +
    r.name +
    "</h2>" +
    chart(true) +
    '<p class="muted">The solid line ends at the last released report. The dashed line joins simulated forecast medians. Shading spans the central 50% and 90% of the forecast distribution.</p></section><section class="side card pad"><h2>' +
    label(lead) +
    " ahead</h2>" +
    stats(r) +
    "<div>" +
    rows("Threshold", one(r.threshold)) +
    rows("Median, count GLM", one(r.components[0])) +
    rows("Median, distributed lag", one(r.components[1])) +
    rows("Median, LightGBM", one(r.components[2])) +
    '</div><a href="#drivers" class="btn">Inspect drivers <span>→</span></a></section></div>' +
    areaTable()
  );
}
function shape(v, c) {
  if (!v) return "<p>Too few supported observations for this curve.</p>";
  const lo = Math.min(0, ...v.effect),
    hi = Math.max(0.01, ...v.effect);
  const x = (i) => 26 + (i * 300) / (v.effect.length - 1),
    y = (d) => 108 - (93 * (d - lo)) / (hi - lo);
  return (
    '<svg class="chart" viewBox="0 0 348 142" role="img" aria-label="Accumulated local effects, centred change in the simulated median"><path d="M26 ' +
    y(0) +
    'H327" stroke="#b0c6c4" stroke-dasharray="4 3"/><polyline fill="none" stroke-width="2.4" stroke="' +
    c +
    '" points="' +
    v.effect.map((d, i) => point(x(i), y(d))).join(" ") +
    '"/>' +
    v.effect
      .map(
        (d, i) =>
          '<circle cx="' +
          x(i) +
          '" cy="' +
          y(d) +
          '" r="3" fill="' +
          c +
          '"><title>' +
          one(v.centres[i]) +
          " · effect " +
          one(d) +
          " · " +
          v.n[i] +
          " rows</title></circle>",
      )
      .join("") +
    '<g font-size="11" fill="#547475"><text x="1" y="13">' +
    one(hi) +
    '</text><text x="1" y="112">' +
    one(lo) +
    '</text><text x="26" y="133">' +
    one(v.centres[0]) +
    '</text><text text-anchor="end" x="324" y="133">' +
    one(v.centres.at(-1)) +
    "</text></g></svg>"
  );
}
function drivers() {
  const r = place(),
    g = Object.entries(r.drivers).sort(
      (a, b) => Math.abs(b[1]) - Math.abs(a[1]),
    );
  const m = Math.max(0.1, ...g.map((a) => Math.abs(a[1]))),
    max = Math.max(...Object.values(task().heat), 0.001);
  const positive = g
    .filter((a) => a[1] > 0)
    .slice(0, 3)
    .map((a) => a[0].toLowerCase());
  const signed = (v) => (v > 0 ? "+" : "") + one(v);
  const heat = ["Temperature", "Precipitation", "Humidity"]
    .map(
      (n) =>
        "<span>" +
        n +
        "</span>" +
        [1, 2, 3]
          .map((i) => {
            let v = task().heat[n + " " + i],
              s = v / max;
            return (
              '<span style="background:rgba(0,102,87,' +
              (0.06 + 0.94 * s) +
              ");color:" +
              (s > 0.52 ? "white" : "#123e40") +
              '">' +
              v.toFixed(2) +
              "</span>"
            );
          })
          .join(""),
    )
    .join("");
  return (
    '<div class="metrics">' +
    [
      ["Temperature", "temp_g1", "°C"],
      ["Precipitation", "rain_g1", "mm"],
      ["Humidity", "humidity_g1", "pp"],
    ]
      .map(
        ([name, k, u]) =>
          '<div class="card pad"><div class="label">' +
          name +
          '</div><b class="num">' +
          signed(r.anomaly[k]) +
          " " +
          u +
          "</b><small>vs. training mean</small></div>",
      )
      .join("") +
    '</div><div class="layout gap equal"><section class="card pad"><span class="eyebrow">' +
    r.name +
    " · LightGBM</span><h2>What moved the median?</h2><p>Contribution in simulated counts from a baseline of " +
    one(r.base) +
    ".</p>" +
    g
      .map(
        ([k, v]) =>
          '<div class="driver"><span>' +
          k +
          '</span><div class="track"><i style="background:' +
          (v >= 0 ? "#067564" : "#977049") +
          ";width:" +
          (Math.abs(v) / m) * 49 +
          "%;left:" +
          (v >= 0 ? 50 : 50 + (v / m) * 49) +
          '%"></i></div><strong>' +
          signed(v) +
          "</strong></div>",
      )
      .join("") +
    '<p class="note">' +
    (positive.length
      ? "Groups associated with a higher median include " +
        positive.join(", ") +
        "."
      : "No group raised the median.") +
    ' These are predictive associations. They do not establish causes or explain the alert probability.</p></section><section class="card pad"><h2>Weather lag importance</h2><p>Mean absolute grouped contribution across held-out rows. Columns show earlier ' +
    unit() +
    's.</p><div class="heat"><span></span>' +
    (weekly() ? ["1–4", "5–8", "9–12"] : ["1", "2", "3"])
      .map((n) => "<span>" + n + "</span>")
      .join("") +
    heat +
    '</div><div class="note">' +
    (r.unusual
      ? "Less certain explanation. The leading group differs from the usual one for this area."
      : "The leading group matches this area’s earlier pattern.") +
    '</div><p class="muted">The cards compare the latest lag group with its training mean. Humidity uses percentage points. The bars explain the raw median before quantile sorting.</p></section></div><div class="card pad gap"><h2>Accumulated local effects</h2><p>Average change in the simulated median within the training range. Points represent groups of at least ten validation rows.</p><div class="layout equal gap"><div><h3>Temperature · °C</h3>' +
    shape(task().ale.temp_g1, "#007c6d") +
    "</div><div><h3>Precipitation · mm</h3>" +
    shape(task().ale.rain_g1, "#347198") +
    "</div></div></div>"
  );
}
function track() {
  const scores = task().scores;
  return (
    '<section class="card"><div class="maphead"><h2>Simulated validation · 2024</h2><p>' +
    task().n +
    " fictional targets at " +
    label(lead) +
    ' ahead across all six areas. These values test the software and have no evidentiary value.</p></div><div class="tabwrap"><table><thead><tr><th>Model</th><th>WIS</th><th>Relative WIS</th><th>50% coverage</th><th>90% coverage</th><th>Mean absolute error</th></tr></thead><tbody>' +
    Object.entries({
      seasonal: "Seasonal reference",
      glm: "Count GLM",
      dlnm: "Distributed lag",
      lgb: "LightGBM",
      ensemble: "Equal ensemble",
    })
      .map(([n, title]) => {
        let s = scores[n];
        return (
          '<tr class="' +
          (n === "ensemble" ? "current" : "") +
          '"><td>' +
          title +
          "</td><td>" +
          s.wis.toFixed(2) +
          "</td><td>" +
          (scores.seasonal.wis
            ? (s.wis / scores.seasonal.wis).toFixed(2)
            : "—") +
          "</td><td>" +
          pct(s.coverage50) +
          "</td><td>" +
          pct(s.coverage90) +
          "</td><td>" +
          one(s.mae) +
          "</td></tr>"
        );
      })
      .join("") +
    '</tbody></table></div></section><div class="layout equal gap"><article class="card pad"><h2>Weighted interval score</h2><p>WIS rewards narrow intervals and penalizes missed counts. Smaller values indicate less error. Relative WIS divides each average score by the seasonal reference on the same rows.</p></article><article class="card pad"><h2>Coverage</h2><p>The share of fictional reports inside each interval, including its endpoints. The dashboard shows one development fold for illustration. No test results are available.</p></article></div>'
  );
}
function methods() {
  return '<div class="layout equal"><section class="card pad methods"><h2>What this demo contains</h2><p>Every case, population, weather series and map in this interface is fictional. The country switch changes the reporting format. These shapes are invented and the area names do not identify study locations.</p><h2>How the simulation works</h2><p>Only records released by the simulated issue date can enter a forecast. Three models contribute equally at each of 23 quantiles. The shaded intervals show uncertainty around the median. A lag refers to earlier reports, while the lead measures how far ahead a forecast looks.</p><h2>What triggers an alert?</h2><p>The threshold is the average for the matching historical period plus two sample standard deviations, using at least three prior seasons. An alert requires at least 50% probability of a count strictly above that threshold.</p></section><section class="card pad methods"><h2>Research status</h2><p>Protocol v2.1 was authorised before registration. Both real data gates remain closed. The 2026 evaluation is retrospective and sealed. No 2027 forecasts are generated. The weekly update job is disabled.</p><h2>Historical analysis</h2><p>Where vintages are missing, the study will label estimates as <strong>retrospective hindcasts using final data with simulated information cutoffs</strong>. This site uses only fictional inputs. The primary reference is seasonal naive. The key secondary comparison pairs the weather ensemble with the same three models without weather across four weekly leads.</p><h2>Sources and licences</h2><p>Fictional inputs were generated for testing. The separate weather preparation uses ERA5 via Open-Meteo and WorldPop under CC BY 4.0, with geoBoundaries and OpenStreetMap contributors. See the <a href="https://github.com/abu-hossain-cs/denguecast-asia/tree/main/data/geography">source and licence record ↗</a>.</p><h2>Study documents</h2><p><a href="https://github.com/abu-hossain-cs/denguecast-asia/blob/main/docs/PROTOCOL.md">Approved protocol ↗</a> · <a href="https://github.com/abu-hossain-cs/denguecast-asia/tree/main/paper">Working manuscript ↗</a> · <a download="SYNTHETIC_ONLY.json" href="latest.json">Demo JSON ↓</a></p><p>This project has no published paper or issued health warnings.</p></section></div>';
}
function render() {
  if (!data) return;
  header();
  $("view").innerHTML = { overview, area: detail, track, drivers, methods }[
    view()
  ]();
}
function openArea(i) {
  selected = Number(i);
  location.hash = "area";
  render();
}
document.addEventListener("change", (e) => {
  if (e.target.id === "mode") {
    mode = e.target.value;
    lead = weekly() ? 4 : 1;
    selected = 0;
    zoom = 1;
    render();
  }
  if (e.target.id === "area") {
    selected = +e.target.value;
    render();
  }
});
document.addEventListener("click", (e) => {
  const a = e.target.closest(
    "[data-zone],[data-open],[data-lead],[data-zoom],#sort",
  );
  if (!a) return;
  const t = a.dataset;
  if (t.open !== undefined) {
    openArea(t.open);
    return;
  }
  if (t.zone !== undefined) selected = +t.zone;
  if (t.lead) lead = +t.lead;
  if (t.zoom !== undefined)
    zoom =
      +t.zoom === 0
        ? 1
        : Math.min(2, Math.max(1, zoom + 0.25 * Number(t.zoom)));
  if (a.id === "sort") sortRisk = !sortRisk;
  render();
  if (t.zone !== undefined && innerWidth <= 850)
    $("view")
      .querySelector(".side")
      .scrollIntoView({ behavior: "smooth", block: "nearest" });
});
document.addEventListener("keydown", (e) => {
  if (e.target.hasAttribute("data-zone") && ["Enter", " "].includes(e.key)) {
    e.preventDefault();
    selected = +e.target.dataset.zone;
    render();
    document.querySelector('[data-zone="' + selected + '"]').focus();
  }
});
window.addEventListener("hashchange", () => {
  render();
  window.scrollTo(0, 0);
});
fetch("latest.json")
  .then((r) => r.json())
  .then((d) => {
    if (
      d.dataset !== "SYNTHETIC_ONLY" ||
      d.banner !== "DEMO - SYNTHETIC DATA" ||
      Object.keys(d.tasks).length !== 8 ||
      Object.values(d.tasks).some((s) =>
        s.areas.some((a) => a.end >= "2026-01-01"),
      )
    )
      throw Error();
    data = d;
    render();
  })
  .catch(() => {
    $("view").innerHTML =
      "<p>Demo data unavailable. No forecast is being issued.</p>";
  });
