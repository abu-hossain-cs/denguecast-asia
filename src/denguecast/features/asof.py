"""Issue-time reconstruction. This harness accepts fictional panels only."""

from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from math import cos, log1p, pi, sin

import numpy as np
import pandas as pd

from denguecast.origins import DAY, month_end
from denguecast.process.climate import periods
from denguecast.process.synthetic import LABEL
from denguecast.vintages import Final, label, predictor

VARIABLES = ("temp", "minimum", "maximum", "rain", "humidity")
LIMIT = date(2025, 12, 31)
REGIONS = (
    "Juniper Bay",
    "Saffron Ridge",
    "Cloudmere",
    "Pearl Reach",
    "Orchid Glen",
    "Copper Vale",
    "Lake Ember",
    "Moonwillow",
    "Cedar Sound",
    "Fern Harbour",
    "Azure Hill",
    "Amber Quay",
)
KEYS = ("country", "unit", "lead", "area", "end")


class Gap(ValueError):
    """A required release or window is unavailable."""


@dataclass(frozen=True)
class Entry:
    end: date
    slot: int
    versions: tuple[tuple[date, int | None], ...]
    weather: tuple[float, ...]
    published: date | None
    population: int
    pop_date: date

    final_cases: Final | None = None
    final_weather: Final | None = None
    weather_versions: tuple = ()

    def version(self, kind, issue, target, delay):
        if kind == "cases":
            return predictor(
                kind,
                self.end,
                self.versions,
                issue,
                target=target,
                agency_days=delay,
                final=self.final_cases,
            )
        versions = self.weather_versions or (
            ((self.published, self.weather),) if self.published else ()
        )
        return predictor(
            kind, self.end, versions, issue, target=target, final=self.final_weather
        )

    def outcome(self, cutoff, *, target):
        return label(
            self.end, self.versions, cutoff, target=target, agency_final=self.final_cases
        )

    def count(self, asof):
        return next((value for d, value in reversed(self.versions) if d <= asof), None)


def issue_for(end, unit, lead):
    if unit == "week" and lead in (1, 2, 4, 8):
        return end - 7 * lead * DAY
    if unit == "month" and lead in (1, 2):
        return month_end(end.year, end.month - lead)
    raise ValueError("Unregistered horizon")


def eligible_weather(end, first_release, *, proof: bool):
    """Dated weather rule. Inputs are local dates for a verified version."""
    if not proof or type(first_release) is not date or first_release < end:
        return None
    return max(end + 7 * DAY, first_release + DAY)


@dataclass
class Panel:
    country: str
    area: str
    unit: str
    entries: list[Entry]
    delay: int
    dataset: str = LABEL

    def __post_init__(self):
        if (
            self.dataset != LABEL
            or not self.area.startswith("SYN-")
            or not self.entries
            or type(self.delay) is not int
            or self.delay < 0
        ):
            raise PermissionError("Fictional panels and documented delays only")
        self.ends = [e.end for e in self.entries]
        first = self.ends[0] - 6 * DAY if self.unit == "week" else self.ends[0].replace(day=1)
        if self.ends[-1] > LIMIT or self.ends != [
            b for a, b in periods(first, self.ends[-1], self.unit)
        ]:
            raise Gap("Mixed range or nonconsecutive dates")
        self.history = defaultdict(list)
        for e in self.entries:
            dates = [d for d, _ in e.versions]
            if dates != sorted(set(dates)) or any(
                d < e.end or (v is not None and (type(v) is not int or v < 0))
                for d, v in e.versions
            ):
                raise Gap("Ambiguous or invalid revision")
            if (
                len(e.weather) != 5
                or e.population <= 0
                or (e.published and e.published < e.end)
            ):
                raise Gap("Invalid weather, release or population")
            if e.final_cases is not None:
                v = e.final_cases.value
                if type(v) is not int or v < 0:
                    raise Gap("Invalid final count")
            if e.weather_versions and e.published:
                raise Gap("Supply either a dated series or a single weather release")
            for _, w in e.weather_versions:
                if len(w) != 5:
                    raise Gap("Invalid weather version")
            if e.final_weather and len(e.final_weather.value) != 5:
                raise Gap("Invalid final weather")
            self.history[e.slot].append(e)

    def snapshot(self, index, lead, *, extra=0, exclude=(), sigma=2.0, audit=None):
        target = self.entries[index]
        end = target.end
        issue = issue_for(end, self.unit, lead)
        if extra not in (0, 1, 2) or end > LIMIT or sigma not in (1, 1.5, 2):
            raise ValueError("Invalid sensitivity or protected observation")
        if target.pop_date > issue:
            raise Gap("Population unavailable")

        def choose(r, kind):
            return r.version(kind, issue, end, self.delay)

        def resolve(r, kind):
            record = choose(r, kind)
            if record is None:
                return None
            if audit is not None:
                audit[(self.area, end, lead, kind, r.end)] = record
            return record.value

        last = bisect_right(self.ends, issue - self.delay * DAY) - 1
        wlast = bisect_right(self.ends, issue) - 1
        while last >= 0 and choose(self.entries[last], "cases") is None:
            last -= 1
        # Stress from the observed eligible endpoint, including late publications.
        last -= extra
        while wlast >= 0 and choose(self.entries[wlast], "weather") is None:
            wlast -= 1
        span = 12 if self.unit == "week" else 3
        if last < 3 or wlast < span:
            raise Gap("Insufficient lags")
        recent = self.entries[last - 3 : last + 1][::-1]
        window = self.entries[wlast - span : wlast + 1][::-1]
        if any(
            r.end.year in exclude or (self.unit == "week" and (r.end - 6 * DAY).year in exclude)
            for r in recent + window
        ):
            raise Gap("Excluded lag window")
        if any(r.pop_date > issue for r in recent + window):
            raise Gap("Unreleased window")
        counts = [resolve(r, "cases") for r in recent]
        weather = [resolve(r, "weather") for r in window]
        if None in counts or any(v is None for v in weather) or not np.isfinite(weather).all():
            raise Gap("Missing interior value")
        weather = np.asarray(weather, dtype=float)
        prior = {
            r.end.year: resolve(r, "cases")
            for r in self.history[target.slot]
            if r.end.year < end.year and r.end.year not in exclude and r.end <= recent[0].end
        }
        past = [v for v in prior.values() if v is not None]
        if len(past) < 3:
            raise Gap("Fewer than three prior matched seasons")
        phase = (target.slot - 1) / (52.1775 if self.unit == "week" else 12)
        row = dict(
            dataset=self.dataset,
            country=self.country,
            area=self.area,
            unit=self.unit,
            lead=lead,
            end=end,
            issue=issue,
            case_end=recent[0].end,
            weather_end=window[0].end,
            case_age=(issue - recent[0].end).days,
            weather_age=(issue - window[0].end).days,
            population=target.population,
            phase=phase,
            seasonal=past[-1],
            persistence=counts[0],
            historical=float(np.mean(past)),
            threshold=float(np.mean(past) + sigma * np.std(past, ddof=1)),
            history_n=len(past),
            mean2=float(np.mean(counts[:2])),
            mean4=float(np.mean(counts)),
        )
        for i in (1, 2):
            row[f"sin{i}"], row[f"cos{i}"] = sin(2 * pi * i * phase), cos(2 * pi * i * phase)
        for i, (r, v) in enumerate(zip(recent, counts, strict=True), 1):
            row[f"case{i}"] = log1p(v)
            row[f"rate{i}"] = log1p(100000 * v / r.population)
        for j, name in enumerate(VARIABLES):
            for i, val in enumerate(weather[:, j]):
                row[f"{name}_lag{i}"] = float(val)
            for i, group in enumerate(np.split(weather[1:, j], 3), 1):
                row[f"{name}_g{i}"] = float(group.sum() if name == "rain" else group.mean())
        return row


def synthetic_panel(country, unit, area, n=0, *, land=False):
    """Generated weekly or monthly histories for software tests. No file input."""
    rng = np.random.default_rng(
        42 + n + int(country == "BD") * 701 + int(unit == "month") * 113
    )
    entries = []
    for k, (_, end) in enumerate(periods(date(2010, 1, 1), LIMIT, unit)):
        slot = (end.timetuple().tm_yday - 1) // 7 + 1 if unit == "week" else end.month
        phase = 2 * pi * (end.timetuple().tm_yday / 365.25 + n / 25)
        t = 26 + 2 * sin(phase) + rng.normal()
        r = rng.gamma(2, 14) * (1.2 + 0.4 * cos(phase))
        pop = 60000 + 12000 * n
        multiplier = 1 if unit == "week" else 4
        y = int(
            rng.negative_binomial(
                14, 14 / (14 + (20 + 4 * n + 10 * sin(phase) + 0.12 * r) * multiplier)
            )
        )
        if (k + n * 7) % 37 in (0, 1, 2):
            y *= 3
        lag = 5 + int(rng.integers(0, 3))
        versions = (
            (end + lag * DAY, max(0, y - 1)),
            (end + 26 * DAY, y),
            (end + 100 * DAY, y + 9),
        )
        # A separate fictional series exercises the alternative-weather code path.
        if land:
            t += 0.4 * cos(phase)
            r *= 1.03
        entries.append(
            Entry(
                end,
                slot,
                versions,
                (
                    t,
                    t - 4 + rng.uniform(-1, 1),
                    t + 5 + rng.uniform(-1, 1),
                    r * multiplier,
                    71 + 6 * cos(phase) + rng.normal(),
                ),
                eligible_weather(end, end + 5 * DAY, proof=True),
                pop,
                date(2009, 1, 1),
            )
        )
    return Panel(country, area, unit, entries, 5)


def assemble(country, unit, lead, *, areas=6, land=False, **options):
    """Separate predictor snapshots from target reads. Keep excluded keys and reasons."""
    rows, loss = [], []
    for n in range(areas):
        panel = synthetic_panel(country, unit, f"SYN-{country}-{n}", n, land=land)
        for index, e in enumerate(panel.entries):
            try:
                if e.end.year in options.get("exclude", ()):
                    raise Gap("Excluded season")
                row = panel.snapshot(index, lead, **options)
                maturity = e.end + 90 * DAY
                outcome = e.outcome(maturity, target=e.end)
                if outcome is None or outcome.value is None:
                    raise Gap("No mature vintage")
                if options.get("audit") is not None:
                    options["audit"][(panel.area, e.end, lead, "label", e.end)] = outcome
                rows.append(dict(row, y=outcome.value, mature=maturity))
            except Gap as exc:
                loss.append((country, unit, lead, panel.area, e.end, str(exc)))
    df = pd.DataFrame(rows)
    if df.empty or df.duplicated(list(KEYS)).any():
        raise Gap("Insufficient or duplicate panel")
    return df, pd.DataFrame(loss, columns=[*KEYS, "reason"])


def fictional(df):
    if df.empty or not (
        df.dataset.eq(LABEL).all()
        and df.area.str.startswith("SYN-").all()
        and df.end.max() <= LIMIT
        and (df.issue < df.end).all()
    ):
        raise PermissionError("Part A accepts synthetic development rows only")
