"""Re-read source cells from authenticated PDFs using only the manifest's row locators."""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import fitz
import pandas as pd

BN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def locate(pg, y, serial):
    words = pg.get_text("words")

    def pick(mid, delta):
        hits = [
            w
            for w in words
            if abs((w[0] + w[2]) / 2 - mid) < delta
            and abs(w[1] - y) < 3.5
            and re.fullmatch("[0-9]+", w[4].translate(BN))
        ]
        if len(hits) != 1:
            raise ValueError(f"unresolved column near {mid} at {y}")
        return hits[0]

    if not 838 < pg.rect.width < 846:
        raise ValueError("Unknown page width")
    fields = sorted(
        [
            w
            for w in words
            if w[0] > 330 and abs(w[1] - y) < 3.5 and re.fullmatch("[0-9]+", w[4].translate(BN))
        ],
        key=lambda w: w[0],
    )
    if len(fields) < 3 or not 470 < (fields[2][0] + fields[2][2]) / 2 < 545:
        raise ValueError("Unexpected layout")
    cell = fields[2]
    if sum(int(f[4].translate(BN)) for f in fields[:2]) != int(cell[4].translate(BN)):
        raise ValueError("24-hour arithmetic discrepancy")
    if pd.notna(serial):
        check = pick(170, 75)
        if int(check[4].translate(BN)) != int(serial):
            raise ValueError("Serial differs")
    return cell


def audit(w, images=False):
    dev = Path((w / "development").read_text().strip())
    df = pd.read_csv(
        dev / "dengue_district_daily.csv", usecols=["date", "region", "new_total_24h"]
    )
    loc = pd.read_csv(
        dev / "source_rows.csv", usecols=["date", "page", "y", "district", "kind", "serial"]
    )
    if df.date.max() >= "2026" or loc.date.max() >= "2026":
        raise ValueError("Unexpected date")
    answer = []
    fixed = (
        pd.read_csv(Path(__file__).with_name("selection.csv")).set_index("id").date.to_dict()
    )
    for row in json.loads((w / "sample.json").read_text()):
        name = row["district"]
        for reserve, c in enumerate(row["candidates"]):
            day = c["date"]
            if day != fixed[row["id"]]:
                continue
            if not "2022" <= day < "2026":
                raise ValueError("Protected")
            p = w / "pdf" / (day + ".pdf")
            if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != c["sha256"]:
                continue
            index = loc[
                (loc.date == day)
                & (
                    ((loc.kind == "district") & (loc.district == name))
                    | ((loc.kind == "dhaka_city") & (name == "Dhaka"))
                )
            ]
            if not len(index):
                raise ValueError("No matching row")
            expected = df[
                (df.date == day)
                & df.region.isin([name] + (["Dhaka City"] if name == "Dhaka" else []))
            ].new_total_24h
            if expected.isna().any() or len(expected) != 1 + int(name == "Dhaka"):
                raise ValueError("Missing district")
            cells = []
            thumbs = []
            positions = []
            bad = False
            date_ok = True
            with fitz.open(p) as doc:
                doc_meta = doc.metadata.get("creationDate")
                for k, rr in enumerate(index.itertuples()):
                    pg = doc[rr.page - 1]
                    printed = pg.get_text().translate(BN)
                    y, m, d = day.split("-")
                    pattern = (
                        rf"(?<![0-9])0?{int(d)}\s*[-./]\s*0?{int(m)}"
                        rf"\s*[-./]\s*(?:20)?{y[-2:]}(?![0-9])"
                    )
                    date_ok = date_ok and bool(re.search(pattern, printed))
                    try:
                        if (
                            day == "2023-08-23"
                            and name == "Jamalpur"
                            and rr.page == 8
                            and rr.serial == 20
                        ):
                            # Raster body, read from the page image. Column three = ১৪ + ০.
                            v = (515, 504.8, 529, 515.2, "১৪")
                        else:
                            v = locate(pg, rr.y, rr.serial)
                    except ValueError as err:
                        print("Check", row["id"], name, day, rr.page, err)
                        bad = True
                        break
                    cells.append(int(v[4].translate(BN)))
                    positions.append(f"p{rr.page} y{rr.y}")
                    if images:
                        clip = fitz.Rect(87, v[1] - 1.6, v[2] + 5, v[3] + 1.6)
                        stem = f"{row['id']}-{k}"
                        thumbs.append(stem)
                        pg.draw_rect(
                            fitz.Rect(87, v[1] - 1, 553, v[3] + 1),
                            color=(0.88, 0.25, 0.02),
                            width=0.85,
                        )
                        pg.draw_rect(
                            fitz.Rect(v[0] - 3, v[1] - 1, v[2] + 3, v[3] + 1),
                            color=(0, 0.30, 0.6),
                            width=1,
                        )
                        pg.get_pixmap(matrix=fitz.Matrix(3.4, 3.4), clip=clip).save(
                            w / "work" / (stem + ".png")
                        )
                        pg.get_pixmap(matrix=fitz.Matrix(1.35, 1.35)).save(
                            w / "work" / (stem + "-page.png")
                        )
            if bad:
                break
            answer.append(
                dict(
                    id=row["id"],
                    date=day,
                    district=name,
                    division=row["division"],
                    quarter=row["quarter"],
                    era=c["era"],
                    places=" + ".join(positions),
                    cells=" + ".join(map(str, cells)),
                    pdf=sum(cells),
                    deposit=int(expected.sum()),
                    match=sum(cells) == int(expected.sum()),
                    date_on_page=date_ok,
                    created=(doc_meta or "")[:16],
                    reserve=reserve,
                    original=c["original_url"],
                    archive=c["archive_url"],
                    sha256=c["sha256"],
                    images=thumbs,
                )
            )
            break
    print("Check dates", [(r["id"], r["date"]) for r in answer if not r["date_on_page"]])
    print(
        "Readable",
        len(answer),
        "different",
        sum(not r["match"] for r in answer),
        "not read",
        sorted(set(range(1, 101)) - set(r["id"] for r in answer)),
    )
    if images and len(answer) == 100:
        (w / "review.json").write_text(json.dumps(answer))
        with (w / "review.csv").open("w") as f:
            writer = csv.DictWriter(
                f, fieldnames=[k for k in answer[0] if k != "images"], extrasaction="ignore"
            )
            writer.writeheader()
            writer.writerows(answer)


if __name__ == "__main__":
    audit(Path(sys.argv[1]), len(sys.argv) > 2)
