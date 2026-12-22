"""Generate the HTML report with python -m restless_earth.report"""

import argparse
from html import escape
from pathlib import Path

import pandas as pd

from restless_earth import analysis, data, charts

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Where the Earth shakes</title>
<style>
:root {{ color-scheme: light; }}
body {{ margin: 0; background: #f9f9f9; color: #191919; font: 16px/1.6 system-ui, sans-serif; }}
main {{ max-width: 1000px; margin: 0 auto; padding: 40px 16px; }}
h1 {{ font-size: 2rem; line-height: 1.2; margin: 0 0 8px; }}
h2 {{ font-size: 1.25rem; margin: 0 0 4px; }}
p {{ max-width: 68ch; }}
section {{ background: #fff; border: 1px solid #e7e7e7; border-radius: 8px; padding: 20px; margin: 24px 0; }}
.note {{ color: #666; }}
.table {{ overflow-x: auto; }}
table {{ border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }}
th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #e7e7e7; }}
</style>
</head>
<body><main>
<h1>Where the Earth shakes</h1>
<p>Magnitude {minimum} or above: {total} earthquakes from {start} through {end}.</p>
<section><h2>The strongest earthquakes trace tectonic plate boundaries</h2>
<p class="note">{map_total} earthquakes of magnitude {map_minimum} or above. Marker size shows magnitude and color shows depth.</p>
{earthquake_map}</section>
<section><h2>Earthquakes by year</h2>
<p class="note">{peak_year} had the most earthquakes ({peak_total}) and {low_year} had the fewest ({low_total}).</p>
{bars}<div class="table">{yearly_table}</div></section>
<section><h2>Earthquake counts drop by a factor of about {factor} for each one-unit increase in magnitude</h2>
<p class="note">Estimated b-value: {b} ± {error}. The global value is usually close to 1.</p>
{law}</section>
<section><h2>The ten largest earthquakes</h2><div class="table">{largest_table}</div></section>
<p class="note">Source: USGS earthquake catalog (earthquake.usgs.gov). All times are in UTC.</p>
</main></body></html>
"""


def _num(value: float, decimals: int = 0) -> str:
    """US number format: 17,560 and 1.05."""
    return f"{value:,.{decimals}f}"


def _table(headers: list[str], rows: list[list[str]]) -> str:
    heading = "".join(f"<th>{escape(c)}</th>" for c in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in f) + "</tr>" for f in rows)
    return f"<table><thead><tr>{heading}</tr></thead><tbody>{body}</tbody></table>"


def build(df: pd.DataFrame, min_magnitude: float, map_magnitude: float) -> str:
    years = analysis.by_year(df)
    b, error = analysis.b_value(df, min_magnitude)
    strong = df[df["mag"] >= map_magnitude]
    peak, low = years.loc[years["total"].idxmax()], years.loc[years["total"].idxmin()]

    def html(fig, include_plotly=False):
        return fig.to_html(
            full_html=False,
            include_plotlyjs="cdn" if include_plotly else False,
            config={"displayModeBar": False, "responsive": True},
        )

    return TEMPLATE.format(
        total=_num(len(df)),
        minimum=_num(min_magnitude, 1),
        start=years["year"].min(),
        end=years["year"].max(),
        map_total=_num(len(strong)),
        map_minimum=_num(map_magnitude, 1),
        earthquake_map=html(charts.earthquake_map(strong), include_plotly=True),
        peak_year=int(peak["year"]),
        peak_total=_num(peak["total"]),
        low_year=int(low["year"]),
        low_total=_num(low["total"]),
        bars=html(charts.yearly_bars(years)),
        yearly_table=_table(
            ["Year", "Earthquakes", "Maximum magnitude"],
            [[str(f.year), _num(f.total), _num(f.maximum, 1)] for f in years.itertuples()],
        ),
        factor=_num(10**b),
        b=_num(b, 2),
        error=_num(error, 2),
        law=html(
            charts.gutenberg_richter(analysis.cumulative_frequency(df), b, min_magnitude)
        ),
        largest_table=_table(
            ["Date", "Magnitude", "Depth (km)", "Location"],
            [
                [f.time.strftime("%Y-%m-%d"), _num(f.mag, 1), _num(f.depth), f.place]
                for f in analysis.largest(df).itertuples()
            ],
        ),
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Generate the earthquake report")
    p.add_argument("--start", type=int, default=2016)
    p.add_argument("--end", type=int, default=2025)
    p.add_argument("--magnitude", type=float, default=5.0)
    p.add_argument("--map-magnitude", type=float, default=6.0)
    p.add_argument("--output", type=Path, default=Path("docs/index.html"))
    a = p.parse_args()
    df = data.load(a.start, a.end, a.magnitude, Path("data"))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(build(df, a.magnitude, a.map_magnitude), encoding="utf-8")
    print(f"{len(df):,} earthquakes -> {a.output}")


if __name__ == "__main__":
    main()
