"""Interactive Plotly charts."""

import math

import pandas as pd
import plotly.graph_objects as go

BLUE = "#257de0"
ORANGE = "#f47230"
INK = "#191919"
MUTED_INK = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
# Use shades of one color. Darker shades indicate greater depth.
BLUE_SCALE = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]


def _style(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin={"l": 60, "r": 20, "t": 20, "b": 50},
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font={"family": "system-ui, sans-serif", "color": MUTED_INK, "size": 13},
        hoverlabel={"bgcolor": "#ffffff", "font": {"color": INK}},
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def earthquake_map(df: pd.DataFrame) -> go.Figure:
    data = df.sort_values("mag")
    fig = go.Figure(
        go.Scattergeo(
            lon=data["longitude"],
            lat=data["latitude"],
            customdata=list(
                zip(
                    data["place"],
                    data["mag"],
                    data["depth"],
                    data["time"].dt.strftime("%Y-%m-%d"),
                )
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>Magnitude %{customdata[1]:.1f}"
                "<br>Depth %{customdata[2]:.0f} km<br>%{customdata[3]}<extra></extra>"
            ),
            marker={
                "size": 8 + (data["mag"] - data["mag"].min()) * 6,
                "color": data["depth"].clip(0, 300),
                "colorscale": BLUE_SCALE,
                "cmin": 0,
                "cmax": 300,
                "opacity": 0.8,
                "line": {"color": "#ffffff", "width": 1},
                "colorbar": {
                    "title": {"text": "Depth (km)"},
                    "tickvals": [0, 100, 200, 300],
                    "ticktext": ["0", "100", "200", "300 or more"],
                    "orientation": "h",
                    "y": -0.12,
                    "len": 0.5,
                    "thickness": 10,
                },
            },
        )
    )
    fig.update_geos(
        projection={"type": "natural earth", "rotation": {"lon": 150}},
        showland=True,
        landcolor="#efefef",
        showcoastlines=True,
        coastlinecolor=AXIS,
        showframe=False,
    )
    _style(fig, 560)
    fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 40})
    return fig


def yearly_bars(summary: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=summary["year"],
            y=summary["total"],
            customdata=summary["maximum"],
            marker={"color": BLUE, "cornerradius": 4},
            hovertemplate=(
                "<b>%{x}</b><br>%{y:,.0f} earthquakes<br>Maximum magnitude: %{customdata:.1f}<extra></extra>"
            ),
        )
    )
    _style(fig, 340)
    fig.update_layout(bargap=0.35)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(title="Earthquakes", rangemode="tozero")
    return fig


def gutenberg_richter(frequency: pd.DataFrame, b: float, min_magnitude: float) -> go.Figure:
    total = frequency.loc[frequency["magnitude"] >= min_magnitude, "cumulative"].max()
    x = frequency["magnitude"]
    law = [10 ** (math.log10(total) - b * (m - min_magnitude)) for m in x]
    fig = go.Figure()
    fig.add_scatter(
        x=x,
        y=frequency["cumulative"],
        mode="markers",
        name="Observed",
        marker={"color": BLUE, "size": 8},
        hovertemplate="Magnitude %{x:.1f} or above<br>%{y:,.0f} earthquakes<extra></extra>",
    )
    fig.add_scatter(
        x=x,
        y=law,
        mode="lines",
        name="Gutenberg-Richter law",
        line={"color": ORANGE, "width": 2},
        hovertemplate="Expected: %{y:,.0f}<extra></extra>",
    )
    _style(fig, 380)
    fig.update_xaxes(title="Minimum magnitude")
    fig.update_yaxes(title="Earthquakes (log scale)", type="log", dtick=1)
    fig.update_layout(legend={"orientation": "h", "y": 1.12, "x": 0})
    return fig
