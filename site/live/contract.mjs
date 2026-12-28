// No loader, URL, fetch or rendering hook. The map never imports this module.
export const PUBLIC_FORECASTS_ENABLED = false;
export function loadForecast() {
  throw new Error("Forecast publication is disabled");
}
const fields = [
  "schema_version",
  "issue_date",
  "target_date",
  "model_version",
  "area_id",
  "intervals",
  "data_status",
  "protocol_tag",
];
const version = /^[a-z0-9][a-z0-9_.-]{0,79}$/i;
function date(s) {
  if (typeof s !== "string" || !/^\d{4}-\d\d-\d\d$/.test(s)) return false;
  const ms = Date.parse(s + "T00:00:00Z");
  return Number.isFinite(ms) && new Date(ms).toISOString().slice(0, 10) === s;
}
function exact(obj, keys) {
  return (
    !!obj &&
    Object.getPrototypeOf(obj) === Object.prototype &&
    Object.keys(obj).length === keys.length &&
    keys.every((k) => Object.hasOwn(obj, k))
  );
}
export function validateShape(v, areaIds) {
  if (
    !exact(v, fields) ||
    v.schema_version !== "dca-map/1" ||
    v.protocol_tag !== "protocol-v2.1" ||
    v.data_status !== "verified" ||
    !areaIds.has(v.area_id) ||
    !date(v.issue_date) ||
    !date(v.target_date) ||
    v.issue_date >= v.target_date ||
    typeof v.model_version !== "string" ||
    !version.test(v.model_version) ||
    /synthe|demo|test|mock|fiction|unverified|sample|rehears/i.test(
      v.model_version,
    )
  )
    return false;
  const w = v.intervals;
  if (!exact(w, ["lower90", "lower50", "median", "upper50", "upper90"]))
    return false;
  const seq = [w.lower90, w.lower50, w.median, w.upper50, w.upper90];
  return seq.every(
    (n, i) => Number.isFinite(n) && n >= 0 && (!i || n >= seq[i - 1]),
  );
}
// An asserted status is never sufficient. The trusted catalogue is deliberately empty.
const releasedDigests = new Set();
export async function verifyFile(bytes, areaIds) {
  if (
    !(bytes instanceof Uint8Array) ||
    bytes.byteLength > 8192 ||
    !bytes.length
  )
    return false;
  try {
    const doc = JSON.parse(
      new TextDecoder("utf-8", { fatal: true }).decode(bytes),
    );
    if (!validateShape(doc, areaIds)) return false;
    const hash = await crypto.subtle.digest("SHA-256", bytes);
    return releasedDigests.has(
      Array.from(new Uint8Array(hash), (b) =>
        b.toString(16).padStart(2, "0"),
      ).join(""),
    );
  } catch {
    return false;
  }
}
