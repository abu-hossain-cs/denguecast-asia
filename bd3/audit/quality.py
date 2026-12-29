"""Descriptive audit of the already date-separated public development files. No estimator."""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd


def verify(raw):
    manifest = []
    for collection, files in [
        ("xmkrm5mpjt.1", ["m00", "mfold0", "mfold1"]),
        ("z5mvwrfgsz.1", ["m10"]),
    ]:
        for name in files:
            table = json.loads((raw / name).read_bytes())
            for i, r in enumerate(table):
                fn = r["filename"]
                if name == "m10":
                    if not fn.lower().endswith(".csv"):
                        continue
                    body = (raw / ("division" + str(i))).read_bytes()
                else:
                    with zipfile.ZipFile(raw / "archive") as z:
                        body = z.read(next(n for n in z.namelist() if n.endswith("/" + fn)))
                value = hashlib.sha256(body).hexdigest()
                if value != r["content_details"]["sha256_hash"]:
                    raise ValueError("Hash failure")
                manifest.append(dict(doi="10.17632/" + collection, file=fn, sha256=value))
    if len(manifest) != 20:
        raise ValueError("Incomplete download")
    return pd.DataFrame(manifest)


def screen(base, dest):
    raw = base / "raw"
    verify(raw).to_csv(dest / "hashes.csv", index=False)
    dev = Path((base / "development").read_text().strip())

    def read(file):
        f = dev / (file + ".csv")
        d = pd.read_csv(f, usecols=["date"], parse_dates=["date"])
        if not d.date.between("2022-01-01", "2025-12-31").all():
            raise ValueError("Protected date")
        return pd.read_csv(f, parse_dates=["date"])

    x = read("dengue_district_daily")
    day = read("source_manifest")
    head = "new_total_24h"
    field = [
        "new_gov_24h",
        "new_pvt_24h",
        head,
        "cum_admitted",
        "cum_deaths",
        "cum_discharged",
        "currently_admitted",
    ]
    dates = pd.date_range("2022-01-01", "2025-12-31")
    mat = x.pivot(index="date", columns="region", values=head)
    assert mat.index.equals(dates) and len(mat.columns) == 65 and len(x) == 65 * len(dates)
    assert not mat.isna().sum(axis=1).between(1, 64).any()
    assert set(mat.index[mat.isna().all(axis=1)]) == set(
        day.loc[day.status != "parsed", "date"]
    )
    assert x[head].dropna().ge(0).all() and (x[head].dropna() % 1 == 0).all()
    gaps = day.loc[day.status != "parsed", ["date", "status"]]
    gaps.to_csv(dest / "gaps.csv", index=False)
    info = dict(
        first=str(dates[0].date()),
        last=str(dates[-1].date()),
        rows=len(x),
        missing_cells=int(x[head].isna().sum()),
        negative={k: int((x[k] < 0).sum()) for k in field},
        status=day.status.value_counts().to_dict(),
    )
    info["row_identity_failures"] = int(
        ((x.new_gov_24h + x.new_pvt_24h) != x[head])[x[head].notna()].sum()
    )
    info["cumulative_admitted_declines"] = int(
        (
            x.pivot(index="date", columns="region", values="cum_admitted")
            .groupby(mat.index.year)
            .diff()
            < 0
        )
        .sum()
        .sum()
    )
    city = mat.pop("Dhaka City")
    outside = mat.Dhaka.copy()
    mat["Dhaka"] = outside + city
    v = read("dengue_division_daily")
    regions = (
        x[x.region_type == "district"].drop_duplicates("region").set_index("region").division
    )
    den = v[(v.division != "Dhaka") | v.includes_dhaka_city].pivot(
        index="date", columns="division", values=head
    )
    groups = pd.DataFrame(
        {
            div: mat[regions[regions == div].index].sum(
                axis=1, min_count=int((regions == div).sum())
            )
            for div in sorted(set(regions))
        }
    )
    info["division_sum_diff"] = int((groups - den).abs().gt(0).sum().sum())
    alt = v[(v.division == "Dhaka") & ~v.includes_dhaka_city].set_index("date")[head]
    info["city_double_check_diff"] = int((den.Dhaka - alt - city).abs().gt(0).sum())
    info["matched_city_days"] = int((den.Dhaka - alt - city).notna().sum())
    comp = []
    issues = []
    for i, name in enumerate(
        [
            "Barishal",
            "Chattogram",
            "Dhaka",
            "Khulna",
            "Mymensingh",
            "Rajshahi",
            "Rangpur",
            "Sylhet",
        ]
    ):
        t = pd.read_csv(raw / ("division" + str(i)))
        t.index = pd.to_datetime(t["Date"], format="%d-%m-%y")
        assert t.index.is_unique and set(t.index) == set(
            pd.date_range("2022-01-01", "2024-12-31")
        )
        val = t.iloc[:, 2 if i == 2 else 1]
        for scope, y in [
            ("Complete district sums", groups[name]),
            ("Including division summaries", den[name]),
        ]:
            pair = pd.concat([val, y], axis=1, join="inner").dropna()
            diff = pair.iloc[:, 1] - pair.iloc[:, 0]
            comp.append(
                dict(
                    scope=scope,
                    division=name,
                    comparable=len(pair),
                    equal=int((diff == 0).sum()),
                    different=int((diff != 0).sum()),
                )
            )
            if scope.startswith("Including"):
                issues.extend(
                    dict(division=name, date=str(date.date()), difference=float(delta))
                    for date, delta in diff[diff != 0].items()
                )
    pd.DataFrame(comp).to_csv(dest / "division_check.csv", index=False)
    pd.DataFrame(issues).to_csv(dest / "division_exceptions.csv", index=False)
    weekly = mat.resample("W-FRI").sum(min_count=7)
    weekly = weekly[weekly.index <= "2025-12-31"]
    support = weekly[weekly.index.year < 2025]
    out = pd.DataFrame(
        {
            "division": regions,
            "complete": support.count(),
            "positive": (support > 0).sum(),
            "five_plus": (support >= 5).sum(),
            "ten_plus": (support >= 10).sum(),
        }
    )
    out["initial"] = (
        (out.complete >= len(support) * 0.90) & (out.positive >= 30) & (out.five_plus >= 10)
    )
    out["stricter"] = out.initial & (out.ten_plus >= 10)
    prior = mat.shift().rolling(7, min_periods=7).median().clip(lower=1)
    flags = {
        "jump": (mat.diff() >= 10) & (mat >= 4 * prior),
        "return_after_zeros": (mat >= 5) & (mat.shift().eq(0).rolling(3).sum() == 3),
        "repeat_end": (mat > 0) & (mat.diff().eq(0).rolling(3).sum() == 3),
    }
    for k, m in flags.items():
        out[k] = m.sum()
    out.index.name = "district"
    out.to_csv(dest / "support.csv")
    info.update(
        weeks_by_year=weekly.groupby(weekly.index.year).count().min(axis=1).to_dict(),
        calendar_weeks=len(support),
        initial=int(out.initial.sum()),
        stricter=int(out.stricter.sum()),
        flags={k: int(m.sum().sum()) for k, m in flags.items()},
    )
    days = json.loads((base / "holidays").read_text())
    volumes = mat.sum(axis=1, min_count=64)
    wd = volumes.index.weekday
    rate = volumes / volumes.groupby(volumes.index.to_period("M")).transform("mean").replace(
        0, np.nan
    )
    isholiday = volumes.index.isin(pd.to_datetime(list(days)))
    byday = []
    for label, mask in [
        (s, wd == i) for i, s in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ] + [
        ("holiday", isholiday),
        ("other", ~isholiday),
        ("post-holiday", np.r_[False, isholiday[:-1]] & ~isholiday),
    ]:
        byday.append(
            dict(
                period=label,
                days=int(rate[mask].count()),
                mean_index=round(rate[mask].mean(), 4),
                median_index=round(rate[mask].median(), 4),
            )
        )
    pd.DataFrame(byday).to_csv(dest / "calendar.csv", index=False)
    qc = read("qc_checks")
    info["repeated_positive_pairs"] = int(((mat == mat.shift()) & (mat > 0)).sum().sum())
    info["same_all_districts"] = int(mat.diff().eq(0).all(axis=1).sum())
    info["repeated_zero_vector"] = int(
        (mat.eq(0).all(axis=1) & mat.shift().eq(0).all(axis=1)).sum()
    )
    info["clustered_returns"] = int((flags["return_after_zeros"].sum(axis=1) >= 5).sum())
    info["clustered_peak"] = int(flags["return_after_zeros"].sum(axis=1).max())
    info["qc_dates"] = int(qc.date.nunique())
    info["qc_target_dates"] = sorted(
        qc[qc.column == head].date.dt.strftime("%Y-%m-%d").unique()
    )
    weather = read("weather_district_daily")
    wcols = ["temperature_2m_mean", "relative_humidity_2m_mean", "precipitation_sum"]
    assert not weather.duplicated(["date", "region"]).any()
    info["weather_gaps"] = int(weather[wcols].isna().any(axis=1).sum())
    info["weather_rows"] = len(weather)
    info["grid_points"] = len(weather[["grid_lat", "grid_lon"]].drop_duplicates())
    checks = []
    for i, districtgroup, a, stamp, link in json.loads((base / "picks").read_text()):
        row = weather[(weather.region == a) & (weather.date == stamp)].iloc[0]
        remote = json.loads((raw / ("era" + str(i))).read_bytes())["daily"]
        assert remote["time"] == [stamp]
        checks.append(
            dict(
                division=districtgroup,
                region=a,
                date=stamp,
                **{k + "_diff": round(row[k] - remote[k][0], 4) for k in wcols},
                source=link,
            )
        )
    pd.DataFrame(checks).to_csv(dest / "weather_check.csv", index=False)
    (dest / "summary.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    screen(Path(sys.argv[1]), Path(__file__).parent)
