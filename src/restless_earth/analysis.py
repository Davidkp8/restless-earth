"""Analyze annual earthquake counts and the Gutenberg-Richter law."""

import math

import numpy as np
import pandas as pd

STEP = 0.1  # the catalog rounds nearly all magnitudes to one decimal place


def by_year(df: pd.DataFrame) -> pd.DataFrame:
    year = df["time"].dt.year.rename("year")
    return df.groupby(year)["mag"].agg(total="size", maximum="max").reset_index()


def cumulative_frequency(df: pd.DataFrame) -> pd.DataFrame:
    """Count earthquakes at or above each magnitude."""
    tenths = (df["mag"] * 10).round().astype(int)
    levels = np.arange(tenths.min(), tenths.max() + 1)
    return pd.DataFrame(
        {"magnitude": levels / 10, "cumulative": [int((tenths >= n).sum()) for n in levels]}
    )


def b_value(df: pd.DataFrame, min_magnitude: float) -> tuple[float, float]:
    """Estimate the b-value by maximum likelihood (Aki, 1965) and return its standard error.

    Subtract half a step from the minimum magnitude to correct for rounding (Utsu, 1966).
    """
    mag = df["mag"].round(1)
    mag = mag[mag >= min_magnitude]
    excess = mag.mean() - (min_magnitude - STEP / 2)
    b = math.log10(math.e) / excess
    return b, b / math.sqrt(len(mag))


def largest(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return df.nlargest(n, "mag")[["time", "mag", "depth", "place"]].reset_index(drop=True)
