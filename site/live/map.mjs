import { locate, weatherURL, summarise, safety } from "./core.mjs";
import { languages } from "./words.mjs";
const $ = (id) => document.getElementById(id);
let lang = "en",
  country = "MY",
  selected = "",
  state = "loading",
  places = [],
  normals = {},
  lastAction = 0;
const cache = new Map(),
  layers = new Map(),
  labels = L.layerGroup(),
  borders = L.layerGroup();
const t = (k) => languages[lang]?.[k] || languages.en[k] || k;
const label = (f) => t(f.properties.name);
const group = () => places.filter((f) => f.properties.id.startsWith(country));
const area = (id) => places.find((f) => f.properties.id === id);
const map = L.map("map", {
  attributionControl: false,
  zoomControl: false,
  zoomSnap: 0.1,
  minZoom: 3,
  maxZoom: 12,
  maxBounds: [
    [0 - 11, 71],
    [38, 132],
  ],
  maxBoundsViscosity: 1,
  keyboard: true,
  scrollWheelZoom: false,
  preferCanvas: true,
}).setView([4, 109], 5);
L.control.zoom({ position: "topright" }).addTo(map);
borders.addTo(map);
labels.addTo(map);
const node = (tag, value, cls = "") => {
  const el = document.createElement(tag);
  el.textContent = value;
  el.className = cls;
  return el;
};
const button = (text, act) => {
  let b = node("button", text);
  b.onclick = act;
  return b;
};
const style = (id) => ({
  color: id === selected ? "#153c43" : "#687980",
  weight: id === selected ? 2.8 : 1,
  fillColor: "#cfd5d7",
  fillOpacity: 1,
  opacity: 1,
});
function drawLabels() {
  labels.clearLayers();
  const occupied = [];
  const add = (pos, text, cls = "label") => {
    const point = map.latLngToContainerPoint(pos),
      width = Math.max(42, text.length * 6.2);
    if (
      occupied.some(
        ([x, y, w]) =>
          Math.abs(x - point.x) < (width + w) / 2 + 4 &&
          Math.abs(y - point.y) < 22,
      )
    )
      return;
    occupied.push([point.x, point.y, width]);
    L.marker(pos, {
      interactive: false,
      keyboard: false,
      icon: L.divIcon({
        className: cls,
        html: node("span", text),
        iconSize: [width, 20],
      }),
    }).addTo(labels);
  };
  if (country === "MY") add([5.6, 108], t("sea"), "ocean");
  else add([20.9, 89.8], t("bay"), "ocean");
  const priority = [...group()].sort(
    (a, b) =>
      Number(b.properties.id === selected) -
      Number(a.properties.id === selected),
  );
  for (const f of priority) add([...f.properties.point].reverse(), label(f));
}
function fit() {
  const bounds = L.latLngBounds([]);
  for (const f of group())
    bounds.extend(layers.get(f.properties.id).getBounds());
  if (bounds.isValid())
    map.fitBounds(bounds, { padding: [26, 30], animate: false });
}
function draw() {
  borders.clearLayers();
  layers.clear();
  for (const f of group()) {
    const id = f.properties.id;
    const layer = L.geoJSON(f, { style: style(id), smoothFactor: 0.2 }).addTo(
      borders,
    );
    layers.set(id, layer);
    layer
      .bindTooltip(node("span", label(f)), { sticky: true })
      .on("click", () => choose(id));
  }
  drawLabels();
}
function message(k) {
  $("locstatus").textContent = k ? t(k) : "";
}
function sync() {
  document
    .querySelectorAll("[data-country]")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.country === country)),
    );
  $("kind").textContent =
    t(country === "MY" ? "my" : "bd") +
    " · " +
    t(country === "MY" ? "states" : "divisions");
  $("back").hidden = !selected;
  $("areas").hidden = !!selected;
  $("heading").textContent = selected ? label(area(selected)) : t("choose");
  $("heading").removeAttribute("data-i");
}
function list() {
  sync();
  $("areas").replaceChildren();
  if (state !== "ready") {
    $("areas").append(node("p", t(state)));
    if (state === "mapError")
      $("areas").append(button(t("retry"), () => location.reload()));
    return;
  }
  const query = $("search").value.trim().toLowerCase();
  const matches = group()
    .filter((f) =>
      [
        f.properties.name,
        label(f),
        f.properties.id,
        languages.en[f.properties.name] || "",
        languages.ms?.[f.properties.name] || "",
        languages.bn?.[f.properties.name] || "",
      ].some((x) => x.toLowerCase().includes(query)),
    )
    .sort((a, b) => label(a).localeCompare(label(b), lang));
  for (const f of matches)
    $("areas").append(button(label(f), () => choose(f.properties.id)));
  if (!matches.length) $("areas").append(node("p", t("none")));
}
function reset(c = country) {
  lastAction++;
  selected = "";
  country = c;
  message("");
  $("search").value = "";
  $("weather").replaceChildren();
  list();
  draw();
  fit();
}
function choose(id, move = true) {
  if (!area(id)) return;
  lastAction++;
  selected = id;
  country = id.slice(0, 2);
  $("search").value = "";
  message("");
  sync();
  draw();
  layers.get(id).bringToFront();
  map.fitBounds(layers.get(id).getBounds(), {
    padding: [34, 40],
    maxZoom: 10,
    animate: false,
  });
  if (move) $("heading").focus({ preventScroll: innerWidth > 910 });
  weather(id);
}
const fmt = (v, unit = "") =>
  new Intl.NumberFormat(lang, { maximumFractionDigits: 1 }).format(v) + unit;
function report(record, flag) {
  const { current: c, days, anomaly: a, zone } = record.data,
    box = $("weather");
  box.replaceChildren();
  if (flag) box.append(node("p", t(flag)));
  const wrap = node("div", "", "now");
  for (const [name, v] of [
    [t("now"), fmt(c.temperature_2m, " °C")],
    [t("rain") + " · " + c.interval / 60 + " min", fmt(c.precipitation, " mm")],
    [t("humidity"), fmt(c.relative_humidity_2m, "%")],
  ]) {
    const el = node("div", name);
    el.append(node("b", v));
    wrap.append(el);
  }
  box.append(wrap);
  const time = node("p", ""),
    source = node("a", "Open-Meteo");
  source.href = "https://open-meteo.com/";
  time.append(
    source,
    " · " +
      t("fixed") +
      " · " +
      c.time.replace("T", " ") +
      " " +
      zone +
      " · " +
      t("updated") +
      " " +
      new Date(record.at).toLocaleString(lang, { timeZone: zone }),
  );
  box.append(time, node("h3", t("week")));
  const table = node("div", "");
  table.setAttribute("role", "table");
  table.setAttribute("aria-label", t("week"));
  function row(items, h = false) {
    const r = node("div", "", h ? "day head" : "day");
    r.setAttribute("role", "row");
    for (const text of items) {
      const cell = node("span", text);
      cell.setAttribute("role", h ? "columnheader" : "cell");
      r.append(cell);
    }
    table.append(r);
  }
  row([t("day"), t("lowhigh"), t("rain"), t("humidity")], true);
  for (const d of days)
    row([
      new Date(d.date + "T12:00Z").toLocaleDateString(lang, {
        weekday: "short",
        day: "numeric",
        timeZone: "UTC",
      }),
      fmt(d.min) + "–" + fmt(d.max, "°"),
      fmt(d.rain, " mm"),
      fmt(d.humidity, "%"),
    ]);
  box.append(table, node("h3", t("anomaly")));
  if (!a) box.append(node("p", t("missing")));
  else {
    const z = node("div", "", "comparison");
    box.append(
      node(
        "p",
        a.key + " · " + t("versus") + " ERA5 " + a.first + "–" + a.last,
      ),
    );
    a.parts.forEach(({ delta }, i) => {
      const el = node("div", t(["temp", "rain", "humidity"][i]));
      el.append(
        node(
          "strong",
          (delta >= 0.05 ? "+" : "") + fmt(delta, [" °C", " mm", " pp"][i]),
        ),
      );
      z.append(el);
    });
    box.append(z, node("p", t("approx")));
  }
  box.append(button(t("refresh"), () => weather(selected, true)));
}
async function weather(id, force = false) {
  const previous = cache.get(id),
    box = $("weather"),
    token = lastAction;
  if (!force && previous && Date.now() - previous.at < 900000)
    return report(previous, navigator.onLine ? "cached" : "offlineCache");
  box.replaceChildren(node("p", t("loading")));
  try {
    if (!navigator.onLine) throw Error();
    const response = await fetch(weatherURL(places, id), {
      credentials: "omit",
      referrerPolicy: "no-referrer",
      cache: "no-store",
      signal: AbortSignal.timeout(15000),
    });
    if (!response.ok) throw Error();
    const record = {
      data: summarise(await response.json(), normals[id]),
      at: Date.now(),
    };
    if (token !== lastAction || selected !== id) return;
    cache.set(id, record);
    report(record);
  } catch {
    if (token !== lastAction || selected !== id) return;
    const key = navigator.onLine ? "error" : "offline";
    if (previous) return report(previous, key + "Cache");
    box.replaceChildren(
      node("p", t(key)),
      button(t("retry"), () => weather(id, true)),
    );
  }
}
$("locate").onclick = () => {
  const token = ++lastAction;
  message("finding");
  locate(places, navigator.geolocation, (id, reason) => {
    if (lastAction !== token) return;
    if (id) choose(id);
    message(reason);
  });
};
$("back").onclick = () => {
  reset();
  $("search").focus();
};
$("search").oninput = () => {
  if (selected) {
    const q = $("search").value;
    reset();
    $("search").value = q;
  }
  lastAction++;
  list();
};
$("search").onkeydown = (e) => {
  if (e.key === "Enter") $("areas").querySelector("button")?.click();
};
$("reset").onclick = fit;
document
  .querySelectorAll("[data-country]")
  .forEach((b) => (b.onclick = () => reset(b.dataset.country)));
function language() {
  lang = $("language").value;
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i]").forEach((e) => {
    if (t(e.dataset.i) !== e.dataset.i) e.textContent = t(e.dataset.i);
  });
  $("search").placeholder = t("search");
  $("search").setAttribute("aria-label", t("search"));
  $("safety").textContent =
    lang === "en" ? safety : t("waiting") + " · " + safety;
  $("translation").hidden = lang === "en";
  $("translation").textContent = t("review");
  $("map").setAttribute("aria-label", t("maplabel"));
  $("switch").setAttribute("aria-label", t("country"));
  for (const name of ["in", "out"]) {
    const b = document.querySelector(".leaflet-control-zoom-" + name);
    b.title = t(name);
    b.setAttribute("aria-label", t(name));
  }
  message("");
  list();
  draw();
  if (selected) {
    lastAction++;
    weather(selected);
  }
}
$("language").onchange = language;
map.on("zoomend", drawLabels);
window.addEventListener("offline", () => message("offline"));
window.addEventListener("online", () => message(""));
const load = async (path) => {
  const r = await fetch(path);
  if (!r.ok) throw Error();
  return r.json();
};
language();
try {
  const [land, my, bd, averages] = await Promise.all(
    ["land.geojson", "MYS.geojson", "BGD.geojson", "monthly.json"].map(load),
  );
  L.geoJSON(land, {
    style: {
      color: "#c5d5ce",
      fillColor: "#f6f4eb",
      fillOpacity: 1,
      weight: 0.8,
    },
    interactive: false,
  }).addTo(map);
  places = my.features.concat(bd.features);
  normals = averages;
  if (places.length !== 24) throw Error();
  state = "ready";
  $("locate").disabled = false;
  reset(country);
} catch {
  state = "mapError";
  list();
}
if (!navigator.onLine) message("offline");
if ("serviceWorker" in navigator)
  navigator.serviceWorker.register("./offline.js").catch(() => {});
