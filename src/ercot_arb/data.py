"""Normalize ERCOT historical settlement point prices to UTC interval starts."""

import argparse
import hashlib
import json
import math
import shutil
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zipfile import ZipFile, is_zipfile
from zoneinfo import ZoneInfo

import pandas as pd
from openpyxl import load_workbook

MARKET_TZ = ZoneInfo("America/Chicago")
HUBS = ("HB_NORTH", "HB_WEST", "HB_HOUSTON")
ARCHIVES = {
    2023: {"da": "969803138", "rt": "969805139"},
    2024: {"da": "1065468714", "rt": "1065471230"},
    2025: {"da": "1177667469", "rt": "1177737535"},
}
PRODUCTS = {"da": "NP4-180-ER", "rt": "NP6-785-ER"}
PRODUCT_URL = "https://www.ercot.com/mp/data-products/data-product-details?id="
DOWNLOAD_URL = "https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId="
COLUMNS = {
    "da": (
        "Delivery Date",
        "Hour Ending",
        "Repeated Hour Flag",
        "Settlement Point",
        "Settlement Point Price",
    ),
    "rt": (
        "Delivery Date",
        "Delivery Hour",
        "Delivery Interval",
        "Repeated Hour Flag",
        "Settlement Point Name",
        "Settlement Point Type",
        "Settlement Point Price",
    ),
}


def interval_start_utc(delivery_date: str, hour: int, interval: int, repeated: str) -> datetime:
    """Convert one-based ERCOT hour and interval labels to a UTC delivery start."""
    if hour not in range(1, 25) or interval not in range(1, 5) or repeated not in ("N", "Y"):
        raise ValueError(f"Invalid ERCOT interval: {delivery_date} {hour} {interval} {repeated}")
    wall_time = datetime.strptime(delivery_date, "%m/%d/%Y") + timedelta(
        hours=hour - 1, minutes=15 * (interval - 1)
    )
    local = wall_time.replace(tzinfo=MARKET_TZ, fold=int(repeated == "Y"))
    utc = local.astimezone(UTC)
    roundtrip = utc.astimezone(MARKET_TZ)
    if roundtrip.replace(tzinfo=None) != wall_time or roundtrip.fold != local.fold:
        raise ValueError(f"Invalid ERCOT daylight-saving interval: {local} ({repeated})")
    return utc


def fetch_archive(cache: Path, year: int, market: str) -> tuple[Path, dict]:
    """Cache a pinned official workbook and record the digest of the source bytes."""
    doc_id = ARCHIVES[year][market]
    url = DOWNLOAD_URL + doc_id
    path = cache / f"{market}-{year}-{doc_id}.zip"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=cache, suffix=".zip", delete=False) as temp:
            temp_path = Path(temp.name)
        try:
            with urlopen(url, timeout=90) as response, temp_path.open("wb") as output:
                shutil.copyfileobj(response, output)
            if not is_zipfile(temp_path):
                raise ValueError(f"ERCOT archive response is not a ZIP: {url}")
            temp_path.replace(path)
        finally:
            temp_path.unlink(missing_ok=True)
    with path.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    return path, {
        "operating_year": year,
        "market": market,
        "document_id": doc_id,
        "product_url": PRODUCT_URL + PRODUCTS[market],
        "download_url": url,
        "sha256": digest,
    }


def read_archive(path: Path, market: str) -> pd.DataFrame:
    """Read only the study hubs from each monthly sheet in the source workbook."""
    with ZipFile(path) as archive:
        members = [name for name in archive.namelist() if name.lower().endswith(".xlsx")]
        if len(members) != 1:
            raise ValueError(f"Expected one workbook in {path}, found {members}")
        payload = archive.read(members[0])

    workbook = load_workbook(BytesIO(payload), read_only=True, data_only=True)
    records = []
    try:
        for sheet in workbook.worksheets:
            rows = sheet.iter_rows(max_col=len(COLUMNS[market]), values_only=True)
            if next(rows, None) != COLUMNS[market]:
                raise ValueError(f"Unexpected {market} header in {path}, sheet {sheet.title}")
            for row in rows:
                if market == "da":
                    date, hour_ending, repeated, hub, price = row
                    if hub not in HUBS:
                        continue
                    hour, minute = hour_ending.split(":")
                    if minute != "00":
                        raise ValueError(f"Unexpected DAM hour ending {hour_ending}")
                    interval = 1
                    hour = int(hour)
                else:
                    date, hour, interval, repeated, hub, point_type, price = row
                    if hub not in HUBS or point_type != "HU":
                        continue

                if not isinstance(price, (int, float)) or not math.isfinite(price):
                    raise ValueError(f"Invalid {market} price in {path}: {row}")
                records.append((interval_start_utc(date, hour, interval, repeated), hub, price))
    finally:
        workbook.close()

    return pd.DataFrame(records, columns=["timestamp_utc", "hub", market])


def validate_coverage(frame: pd.DataFrame, year: int, market: str, freq: str) -> None:
    """Check uniqueness and complete timestamp coverage by operating year and hub."""
    expected = pd.date_range(
        datetime(year, 1, 1, tzinfo=MARKET_TZ),
        datetime(year + 1, 1, 1, tzinfo=MARKET_TZ),
        freq=freq,
        inclusive="left",
    ).tz_convert("UTC")
    for hub in HUBS:
        timestamps = pd.DatetimeIndex(frame.loc[frame["hub"] == hub, "timestamp_utc"])
        duplicate = timestamps[timestamps.duplicated()]
        missing = expected.difference(timestamps)
        extra = timestamps.difference(expected)
        if len(duplicate) or len(missing) or len(extra):
            raise ValueError(
                f"{year} {market} {hub}: {len(duplicate)} duplicate, "
                f"{len(missing)} missing and {len(extra)} unexpected intervals. "
                f"Examples: duplicates={list(duplicate[:3])}, missing={list(missing[:3])}, "
                f"unexpected={list(extra[:3])}."
            )


def align_markets(da: pd.DataFrame, rt: pd.DataFrame, year: int) -> pd.DataFrame:
    """Broadcast each hourly market award price across its four physical quarters."""
    validate_coverage(da, year, "DA", "h")
    validate_coverage(rt, year, "RT", "15min")
    aligned = rt.assign(hour_utc=rt["timestamp_utc"].dt.floor("h")).merge(
        da.rename(columns={"timestamp_utc": "hour_utc"}),
        on=["hour_utc", "hub"],
        how="left",
        validate="many_to_one",
    )
    if aligned["da"].isna().any():
        raise ValueError(f"{year} contains RT intervals without a DA price")
    return aligned[["timestamp_utc", "hub", "da", "rt"]]


def build_prices(years: list[int], data_dir: Path) -> pd.DataFrame:
    """Fetch and align the requested ERCOT operating years."""
    frames = []
    sources = []
    for year in sorted(set(years)):
        markets = {}
        for market in ("da", "rt"):
            path, source = fetch_archive(data_dir / "raw", year, market)
            print(f"Reading {path.name}", flush=True)
            markets[market] = read_archive(path, market)
            sources.append(source)
        frames.append(align_markets(markets["da"], markets["rt"], year))

    prices = pd.concat(frames, ignore_index=True).sort_values(["timestamp_utc", "hub"])
    provenance = {
        "timezone": str(MARKET_TZ),
        "timestamp_label": "UTC interval start for the Central operating calendar",
        "price_units": "USD/MWh",
        "da_alignment": "Each hourly settlement point price applies to four RT quarters",
        "rows": len(prices),
        "archives": sources,
    }
    (data_dir / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", "utf-8")
    return prices


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years", type=int, nargs="+", choices=ARCHIVES, default=list(ARCHIVES))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    prices = build_prices(args.years, args.data_dir)
    destination = args.data_dir / "prices.csv"
    prices.to_csv(destination, index=False)
    print(f"Wrote {len(prices):,} rows to {destination}")


if __name__ == "__main__":
    main()
