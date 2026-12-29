"""Read only the audited, chronological 2022–25 prefix of the pinned public CSV."""

import hashlib
import io
from datetime import date, timedelta
from zipfile import ZipFile

import pandas as pd


def bounded_prefix(stream, first=date(2022, 1, 1), last=date(2025, 12, 31), per_day=65):
    if first.year < 2022 or last.year > 2025 or first > last or per_day <= 0:
        raise ValueError("Development calendar only")
    head = stream.readline()
    if not head.startswith(b"date,region,"):
        raise ValueError("No date prefix")
    out = io.BytesIO()
    out.write(head)
    for offset in range((last - first).days + 1):
        key = (first + timedelta(days=offset)).isoformat().encode() + b","
        for _ in range(per_day):
            # Verify a date before requesting any non-date field. No look-ahead row.
            if stream.read(11) != key:
                raise ValueError("Unexpected date or layout")
            rest = stream.readline()
            if not rest.endswith(b"\n"):
                raise ValueError("Truncated row")
            out.write(key + rest)
    return out.getvalue()


def development(path):
    with ZipFile(path) as z:
        match = [k for k in z.namelist() if k.endswith("/dengue_district_daily.csv")]
        if len(match) != 1:
            raise ValueError("Check version")
        with z.open(match[0]) as stream:
            raw = bounded_prefix(stream)
    data = pd.read_csv(io.BytesIO(raw), parse_dates=["date"])
    if data.duplicated(["date", "region"]).any() or data.region.nunique() != 65:
        raise ValueError("Unexpected source grid")
    return data, hashlib.sha256(raw).hexdigest()


DEV_SHA = "a5703e090f8673ed693f323eb0c57a68cba0d1b856be7c5cefd3a234bab09948"


def panels(df):
    if not df.date.between("2022-01-01", "2025-12-31").all():
        raise ValueError("Development dates only")

    def wide(name):
        x = df.pivot(index="date", columns="region", values=name)
        x["Dhaka"] = x.Dhaka + x.pop("Dhaka City")
        return x

    new = wide("new_total_24h")
    if new.lt(0).any().any() or (new % 1).fillna(0).ne(0).any().any():
        raise ValueError("Invalid target")
    return new, wide("cum_admitted"), wide("currently_admitted")


def by_week(x):
    if not x.index.equals(pd.date_range(x.index[0], x.index[-1], freq="D")):
        raise ValueError("Preserve the daily calendar including missing dates")
    return x.groupby(x.index + pd.to_timedelta((4 - x.index.dayofweek) % 7, unit="D"))


def weekly(x):
    return by_week(x).sum(min_count=7).loc[:"2025-12-31"]


def zero_checks(d, c, active):
    # Never infer that a previous admission is a new admission.
    w = weekly(d)
    zero = w.eq(0)
    diff = c.groupby(c.index.year).diff()

    def days(mask):
        return by_week(mask.astype(int)).sum().reindex_like(w)

    valid = days(diff.notna())
    up = zero & days(diff.gt(0)).gt(0)
    care = zero & days(active.gt(0)).gt(0)
    close = zero & active.reindex_like(w).gt(0)
    through = zero & days(active.gt(0)).eq(7)
    prev = c.reindex_like(w).shift()
    end = c.reindex_like(w)
    comparable = (end.notna() & prev.notna()).mul(
        w.index.year == (w.index - pd.Timedelta(7, "D")).year, axis="index"
    )
    gain = zero & comparable & end.gt(prev)
    stale = through & days(active.groupby(active.index.year).diff().eq(0)).eq(7)
    return dict(
        complete=w.notna(),
        zero=zero,
        all_deltas=zero & valid.eq(7),
        some_deltas=zero & valid.gt(0),
        any_daily_rise=up,
        comparable_endpoints=zero & comparable,
        net_rise=gain,
        any_current=care,
        end_current=close,
        all_days_current=through,
        unchanged_current=stale,
        rise_and_current=(up | gain) & care,
        incomplete_other=zero & days(active.notna() & c.notna()).lt(7),
        broad_flag=care | up | gain,
    )


def grid(w, year, h):
    if year not in [2024, 2025] or h not in (1, 2, 3, 4):
        raise ValueError("Only the two development windows and four leads")
    if w.index.max() > pd.Timestamp("2025-12-31") or not w.index.equals(
        pd.date_range(w.index.min(), w.index.max(), freq="W-FRI")
    ):
        raise ValueError("Preserve every development calendar slot")
    dates = pd.date_range(f"{year}-01-01", f"{year}-10-31", freq="W-FRI")
    past = w.shift(1).rolling(4, min_periods=4).mean().loc[dates]
    target = w.shift(-h).loc[dates]
    seasonal = w.shift(52 - h).loc[dates].notna()
    return target, past, seasonal


def make_table(w, vol, *, mature=False):
    import numpy as np

    a = w.loc[: "2023-12-01" if mature else "2023-12-31"]
    thresholds = {
        f"P{q}": a.quantile(q / 100, interpolation="higher").clip(lower=4) for q in (75, 90)
    }
    if a.count().min() < 52:
        raise ValueError("Insufficient threshold history")
    parts = []
    for year in (2024, 2025):
        for h in (1, 2, 3, 4):
            y, past, season = grid(w, year, h)
            eligible = past.notna() & y.notna()
            for rule, t in [*thresholds.items(), ("Surge", None)]:
                event = y.gt(t) if t is not None else y.ge(10) & y.ge(1.5 * past)
                paired = eligible & event
                r = pd.DataFrame(index=w.columns)
                r["window"] = year
                r["lead"] = h
                r["definition"] = rule
                r["threshold_gt"] = t if t is not None else pd.NA
                r["scheduled"] = len(y)
                r["missing_target"] = y.isna().sum()
                r["missing_history_with_target"] = (past.isna() & y.notna()).sum()
                r["paired"] = eligible.sum()
                r["events"] = paired.sum()
                r["non_events"] = (eligible & ~event).sum()
                r["also_seasonal"] = (eligible & season).sum()
                r["events_with_seasonal"] = (paired & season).sum()
                r["non_events_with_seasonal"] = (eligible & ~event & season).sum()
                r["at_least_3_each"] = r.events.ge(3) & r.non_events.ge(3)
                r["at_least_8_each"] = r.events.ge(8) & r.non_events.ge(8)
                r["past_volume"] = vol if year == 2025 else pd.NA
                r["grade_ceiling"] = (
                    (r.at_least_8_each & r.paired.ge(25) & vol) if year == 2025 else pd.NA
                )
                r["reference_weeks"] = a.count() if t is not None else pd.NA
                for col in ["threshold_gt", "reference_weeks"]:
                    r[col] = r[col].astype("Int64")
                parts.append(r.rename_axis("district").reset_index())
    result = pd.concat(parts, ignore_index=True)
    assert np.all(result.events + result.non_events == result.paired)
    assert np.all(
        result.missing_target + result.missing_history_with_target + result.paired
        == result.scheduled
    )
    return result
