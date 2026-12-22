import numpy as np
import pandas as pd
import pytest

from restless_earth import analysis, data
from restless_earth.report import _num, _table


def raw(**changes):
    row = {
        "id": "a", "time": "2024-01-01T07:10:09.476Z", "latitude": 37.5, "longitude": 137.2,
        "depth": 10.0, "mag": 7.5, "place": "Noto, Japan", "type": "earthquake",
    }
    return row | changes


def test_clean_removes_duplicates_nulls_and_non_earthquake_events():
    df = data.clean(
        pd.DataFrame([
            raw(), raw(), raw(id="b", type="nuclear explosion"),
            raw(id="c", mag=None), raw(id="d", place=None, time="2023-01-01T00:00:00Z"),
        ])
    )
    assert df["id"].tolist() == ["d", "a"]
    assert df["place"].iloc[0] == "Unnamed location"
    assert str(df["time"].dt.tz) == "UTC"


def test_b_value_recovers_simulated_value():
    # Exponential distribution with b = 1 starting at 4.95, rounded to tenths as in the catalog.
    rng = np.random.default_rng(0)
    mag = 4.95 + rng.exponential(1 / np.log(10), 50_000)
    b, error = analysis.b_value(pd.DataFrame({"mag": mag.round(1)}), 5.0)
    assert b == pytest.approx(1.0, abs=0.02)
    assert 0 < error < 0.01


def test_cumulative_frequency():
    f = analysis.cumulative_frequency(pd.DataFrame({"mag": [5.0, 5.0, 5.1, 5.3]}))
    assert f["magnitude"].tolist() == [5.0, 5.1, 5.2, 5.3]
    assert f["cumulative"].tolist() == [4, 2, 1, 1]


def test_by_year():
    df = pd.DataFrame({
        "time": pd.to_datetime(["2023-05-01", "2024-01-01", "2024-02-01"], utc=True),
        "mag": [5.0, 6.0, 7.0],
    })
    assert analysis.by_year(df).values.tolist() == [[2023, 1, 5.0], [2024, 2, 7.0]]


def test_formatting_and_escaping():
    assert _num(17560) == "17,560"
    assert _num(1.049, 2) == "1.05"
    assert "<script>" not in _table(["x"], [["<script>"]])
