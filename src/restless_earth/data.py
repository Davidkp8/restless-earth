"""Download and clean the USGS earthquake catalog."""

from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
COLUMNS = ["id", "time", "latitude", "longitude", "depth", "mag", "place", "type"]


def download_year(year: int, min_magnitude: float) -> pd.DataFrame:
    # Request one year at a time because the service returns at most 20,000 rows.
    response = requests.get(
        URL,
        params={
            "format": "csv",
            "starttime": f"{year}-01-01",
            "endtime": f"{year}-12-31T23:59:59.999",
            "minmagnitude": min_magnitude,
            "orderby": "time-asc",
        },
        timeout=60,
    )
    response.raise_for_status()
    return pd.read_csv(StringIO(response.text))


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Keep unique earthquakes with coordinates and magnitude, and convert times to UTC."""
    df = raw[COLUMNS].copy()
    df["time"] = pd.to_datetime(df["time"], utc=True, format="ISO8601")
    df = df[df["type"] == "earthquake"]
    df = df.dropna(subset=["time", "latitude", "longitude", "depth", "mag"])
    df = df.drop_duplicates(subset="id").sort_values("time")
    df["place"] = df["place"].fillna("Unnamed location")
    return df.drop(columns="type").reset_index(drop=True)


def load(start: int, end: int, min_magnitude: float, folder: Path) -> pd.DataFrame:
    """Read the local copy if available. Otherwise, download and save the data."""
    file = folder / f"earthquakes_{start}_{end}_m{min_magnitude}.csv"
    if file.exists():
        return pd.read_csv(file, parse_dates=["time"])
    with ThreadPoolExecutor(max_workers=3) as pool:
        parts = list(
            pool.map(lambda a: download_year(a, min_magnitude), range(start, end + 1))
        )
    df = clean(pd.concat(parts, ignore_index=True))
    folder.mkdir(parents=True, exist_ok=True)
    df.to_csv(file, index=False)
    return df
