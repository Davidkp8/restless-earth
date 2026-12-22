"""Genera el informe HTML: python -m terremotos.informe"""

import argparse
from html import escape
from pathlib import Path

import pandas as pd

from terremotos import analisis, datos, graficos

PLANTILLA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dónde tiembla la Tierra</title>
<style>
:root {{ color-scheme: light; }}
body {{ margin: 0; background: #f9f9f9; color: #191919; font: 16px/1.6 system-ui, sans-serif; }}
main {{ max-width: 1000px; margin: 0 auto; padding: 40px 16px; }}
h1 {{ font-size: 2rem; line-height: 1.2; margin: 0 0 8px; }}
h2 {{ font-size: 1.25rem; margin: 0 0 4px; }}
p {{ max-width: 68ch; }}
section {{ background: #fff; border: 1px solid #e7e7e7; border-radius: 8px; padding: 20px; margin: 24px 0; }}
.nota {{ color: #666; }}
.tabla {{ overflow-x: auto; }}
table {{ border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }}
th, td {{ text-align: left; padding: 8px; border-bottom: 1px solid #e7e7e7; }}
</style>
</head>
<body><main>
<h1>Dónde tiembla la Tierra</h1>
<p>{total} terremotos de magnitud {minima} o más entre {desde} y {hasta}.</p>
<section><h2>Los más fuertes dibujan los bordes de las placas</h2>
<p class="nota">{total_mapa} terremotos de magnitud {minima_mapa} o más. El tamaño es la magnitud y el color, la profundidad.</p>
{mapa}</section>
<section><h2>Terremotos por año</h2>
<p class="nota">El año con más fue {anio_max}, con {total_max}; el que menos, {anio_min}, con {total_min}.</p>
{barras}<div class="tabla">{tabla_anios}</div></section>
<section><h2>Un grado más de magnitud, unas {factor} veces menos terremotos</h2>
<p class="nota">Valor b estimado: {b} ± {error}. En el conjunto del planeta suele rondar 1.</p>
{ley}</section>
<section><h2>Los diez mayores</h2><div class="tabla">{tabla_mayores}</div></section>
<p class="nota">Datos: catálogo del USGS (earthquake.usgs.gov). Horas en UTC.</p>
</main></body></html>
"""


def _num(valor: float, decimales: int = 0) -> str:
    """Formato español: 17.560 y 1,05."""
    return f"{valor:,.{decimales}f}".translate(str.maketrans(",.", ".,"))


def _tabla(cabeceras: list[str], filas: list[list[str]]) -> str:
    cab = "".join(f"<th>{escape(c)}</th>" for c in cabeceras)
    cuerpo = "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in f) + "</tr>" for f in filas)
    return f"<table><thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table>"


def construir(df: pd.DataFrame, magnitud_minima: float, magnitud_mapa: float) -> str:
    anios = analisis.por_anio(df)
    b, error = analisis.valor_b(df, magnitud_minima)
    fuertes = df[df["mag"] >= magnitud_mapa]
    pico, valle = anios.loc[anios["total"].idxmax()], anios.loc[anios["total"].idxmin()]

    def html(fig, con_plotly=False):
        return fig.to_html(
            full_html=False,
            include_plotlyjs="cdn" if con_plotly else False,
            config={"displayModeBar": False, "responsive": True},
        )

    return PLANTILLA.format(
        total=_num(len(df)),
        minima=_num(magnitud_minima, 1),
        desde=anios["anio"].min(),
        hasta=anios["anio"].max(),
        total_mapa=_num(len(fuertes)),
        minima_mapa=_num(magnitud_mapa, 1),
        mapa=html(graficos.mapa(fuertes), con_plotly=True),
        anio_max=int(pico["anio"]),
        total_max=_num(pico["total"]),
        anio_min=int(valle["anio"]),
        total_min=_num(valle["total"]),
        barras=html(graficos.barras_por_anio(anios)),
        tabla_anios=_tabla(
            ["Año", "Terremotos", "Magnitud máxima"],
            [[str(f.anio), _num(f.total), _num(f.maxima, 1)] for f in anios.itertuples()],
        ),
        factor=_num(10**b),
        b=_num(b, 2),
        error=_num(error, 2),
        ley=html(
            graficos.gutenberg_richter(analisis.frecuencia_acumulada(df), b, magnitud_minima)
        ),
        tabla_mayores=_tabla(
            ["Fecha", "Magnitud", "Profundidad (km)", "Lugar"],
            [
                [f.time.strftime("%d/%m/%Y"), _num(f.mag, 1), _num(f.depth), f.place]
                for f in analisis.mayores(df).itertuples()
            ],
        ),
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Genera el informe de terremotos")
    p.add_argument("--desde", type=int, default=2016)
    p.add_argument("--hasta", type=int, default=2025)
    p.add_argument("--magnitud", type=float, default=5.0)
    p.add_argument("--magnitud-mapa", type=float, default=6.0)
    p.add_argument("--salida", type=Path, default=Path("docs/index.html"))
    a = p.parse_args()
    df = datos.cargar(a.desde, a.hasta, a.magnitud, Path("data"))
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    a.salida.write_text(construir(df, a.magnitud, a.magnitud_mapa), encoding="utf-8")
    print(f"{len(df)} terremotos -> {a.salida}")


if __name__ == "__main__":
    main()
