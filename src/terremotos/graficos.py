"""Gráficos interactivos con Plotly."""

import math

import pandas as pd
import plotly.graph_objects as go

AZUL = "#257de0"
NARANJA = "#f47230"
TINTA = "#191919"
TINTA_SUAVE = "#666666"
REJILLA = "#e7e7e7"
EJE = "#c2c2c2"
# Un solo tono, de claro a oscuro: más oscuro es más profundo.
ESCALA_AZUL = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]


def _estilo(fig: go.Figure, alto: int) -> go.Figure:
    fig.update_layout(
        height=alto,
        margin={"l": 60, "r": 20, "t": 20, "b": 50},
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font={"family": "system-ui, sans-serif", "color": TINTA_SUAVE, "size": 13},
        hoverlabel={"bgcolor": "#ffffff", "font": {"color": TINTA}},
    )
    fig.update_xaxes(showgrid=False, linecolor=EJE)
    fig.update_yaxes(gridcolor=REJILLA, zeroline=False)
    return fig


def mapa(df: pd.DataFrame) -> go.Figure:
    datos = df.sort_values("mag")
    fig = go.Figure(
        go.Scattergeo(
            lon=datos["longitude"],
            lat=datos["latitude"],
            customdata=list(
                zip(
                    datos["place"],
                    datos["mag"],
                    datos["depth"],
                    datos["time"].dt.strftime("%d/%m/%Y"),
                )
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>Magnitud %{customdata[1]:.1f}"
                "<br>Profundidad %{customdata[2]:.0f} km<br>%{customdata[3]}<extra></extra>"
            ),
            marker={
                "size": 8 + (datos["mag"] - datos["mag"].min()) * 6,
                "color": datos["depth"].clip(0, 300),
                "colorscale": ESCALA_AZUL,
                "cmin": 0,
                "cmax": 300,
                "opacity": 0.8,
                "line": {"color": "#ffffff", "width": 1},
                "colorbar": {
                    "title": {"text": "Profundidad (km)"},
                    "tickvals": [0, 100, 200, 300],
                    "ticktext": ["0", "100", "200", "300 o más"],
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
        coastlinecolor=EJE,
        showframe=False,
    )
    _estilo(fig, 560)
    fig.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 40})
    return fig


def barras_por_anio(resumen: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=resumen["anio"],
            y=resumen["total"],
            customdata=resumen["maxima"],
            marker={"color": AZUL, "cornerradius": 4},
            hovertemplate=(
                "<b>%{x}</b><br>%{y} terremotos<br>Máxima: %{customdata:.1f}<extra></extra>"
            ),
        )
    )
    _estilo(fig, 340)
    fig.update_layout(bargap=0.35)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(title="Terremotos", rangemode="tozero")
    return fig


def gutenberg_richter(frecuencia: pd.DataFrame, b: float, magnitud_minima: float) -> go.Figure:
    total = frecuencia.loc[frecuencia["magnitud"] >= magnitud_minima, "acumulado"].max()
    x = frecuencia["magnitud"]
    ley = [10 ** (math.log10(total) - b * (m - magnitud_minima)) for m in x]
    fig = go.Figure()
    fig.add_scatter(
        x=x,
        y=frecuencia["acumulado"],
        mode="markers",
        name="Observado",
        marker={"color": AZUL, "size": 8},
        hovertemplate="Magnitud %{x:.1f} o más<br>%{y} terremotos<extra></extra>",
    )
    fig.add_scatter(
        x=x,
        y=ley,
        mode="lines",
        name="Ley de Gutenberg-Richter",
        line={"color": NARANJA, "width": 2},
        hovertemplate="Esperado: %{y:.0f}<extra></extra>",
    )
    _estilo(fig, 380)
    fig.update_xaxes(title="Magnitud mínima")
    fig.update_yaxes(title="Terremotos (escala logarítmica)", type="log", dtick=1)
    fig.update_layout(legend={"orientation": "h", "y": 1.12, "x": 0})
    return fig
