// All coordinates are [longitude, latitude]. No visitor coordinates leave lookup().
function ringContains(ring, x, y) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [a, b] = ring[i],
      [c, d] = ring[j];
    if (b > y !== d > y && x < ((c - a) * (y - b)) / (d - b) + a)
      inside = !inside;
  }
  return inside;
}
export function lookup(features, x, y) {
  if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
  const matches = features.filter(({ geometry: g }) => {
    const polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
    return polys.some(
      ([shell, ...holes]) =>
        ringContains(shell, x, y) && !holes.some((r) => ringContains(r, x, y)),
    );
  });
  return matches.length === 1 ? matches[0].properties.id : null;
}
export function locate(features, geo, result) {
  if (!geo) return result(null, "unsupported");
  geo.getCurrentPosition(
    (position) => {
      const id = lookup(
        features,
        position.coords.longitude,
        position.coords.latitude,
      );
      result(id, id ? "found" : "outside");
    },
    (error) => result(null, error.code === 1 ? "denied" : "unavailable"),
    { enableHighAccuracy: false, timeout: 12000, maximumAge: 0 },
  );
}
export function weatherURL(features, id) {
  const area = features.find((f) => f.properties.id === id);
  if (!area) throw Error("Unknown area");
  const [longitude, latitude] = area.properties.point;
  const timezone = id.startsWith("MY-") ? "Asia/Kuala_Lumpur" : "Asia/Dhaka";
  return (
    "https://api.open-meteo.com/v1/forecast?" +
    new URLSearchParams({
      latitude,
      longitude,
      timezone,
      current: "temperature_2m,precipitation,relative_humidity_2m",
      daily:
        "temperature_2m_max,temperature_2m_min,temperature_2m_mean,precipitation_sum,relative_humidity_2m_mean",
      past_days: "62",
      forecast_days: "7",
    })
  );
}
const valid = (t, r, h) =>
  Number.isFinite(t) &&
  t >= -80 &&
  t <= 70 &&
  Number.isFinite(r) &&
  r >= 0 &&
  Number.isFinite(h) &&
  h >= 0 &&
  h <= 100;
export function summarise(raw, base) {
  const d = raw.daily,
    c = raw.current,
    start = d.time.indexOf(c.time.slice(0, 10));
  if (
    !valid(c.temperature_2m, c.precipitation, c.relative_humidity_2m) ||
    start < 0 ||
    !(c.interval > 0)
  )
    throw Error("Invalid current");
  const days = Array.from({ length: 7 }, (_, n) => {
    const i = start + n,
      date = d.time[i],
      min = d.temperature_2m_min[i],
      max = d.temperature_2m_max[i],
      rain = d.precipitation_sum[i],
      humidity = d.relative_humidity_2m_mean[i];
    if (
      date !==
        new Date(Date.parse(d.time[start]) + 86400000 * n)
          .toISOString()
          .slice(0, 10) ||
      !valid(min, rain, humidity) ||
      !valid(max, rain, humidity) ||
      min > max
    )
      throw Error("Invalid day");
    return { date, min, max, rain, humidity };
  });
  const [year, month] = days[0].date.split("-").map(Number);
  const last = new Date(Date.UTC(year, month - 1, 0)),
    key = last.toISOString().slice(0, 7);
  const indexes = d.time
    .map((t, i) => (t.startsWith(key + "-") ? i : -1))
    .filter((i) => i >= 0);
  const values = indexes.map((i) => [
    d.temperature_2m_mean[i],
    d.precipitation_sum[i],
    d.relative_humidity_2m_mean[i],
  ]);
  let anomaly = null;
  if (
    base &&
    last.getUTCFullYear() > base.last &&
    indexes.length === last.getUTCDate() &&
    indexes.every(
      (i, n) => d.time[i] === key + "-" + String(n + 1).padStart(2, "0"),
    ) &&
    values.every((v) => valid(...v))
  ) {
    const normal = base.months[last.getUTCMonth()];
    const parts = normal.map((v, k) => {
      const recent =
        values.reduce((a, row) => a + row[k], 0) /
        (k === 1 ? 1 : values.length);
      return { recent, normal: v, delta: recent - v };
    });
    anomaly = { key, first: base.first, last: base.last, parts };
  }
  return { current: c, days, anomaly, zone: raw.timezone };
}
export const safety =
  "No verified dengue forecast yet - awaiting official data";
