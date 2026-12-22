"""Cálculos sobre el catálogo: frecuencia por año y ley de Gutenberg-Richter."""

import math

import numpy as np
import pandas as pd

PASO = 0.1  # el catálogo redondea casi todas las magnitudes a una décima


def por_anio(df: pd.DataFrame) -> pd.DataFrame:
    anio = df["time"].dt.year.rename("anio")
    return df.groupby(anio)["mag"].agg(total="size", maxima="max").reset_index()


def frecuencia_acumulada(df: pd.DataFrame) -> pd.DataFrame:
    """Cuántos terremotos hay de cada magnitud o mayores."""
    decimas = (df["mag"] * 10).round().astype(int)
    niveles = np.arange(decimas.min(), decimas.max() + 1)
    return pd.DataFrame(
        {"magnitud": niveles / 10, "acumulado": [int((decimas >= n).sum()) for n in niveles]}
    )


def valor_b(df: pd.DataFrame, magnitud_minima: float) -> tuple[float, float]:
    """Valor b por máxima verosimilitud (Aki, 1965) y su error estándar.

    Se resta medio paso a la magnitud mínima para corregir el redondeo (Utsu, 1966).
    """
    mag = df["mag"].round(1)
    mag = mag[mag >= magnitud_minima]
    exceso = mag.mean() - (magnitud_minima - PASO / 2)
    b = math.log10(math.e) / exceso
    return b, b / math.sqrt(len(mag))


def mayores(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return df.nlargest(n, "mag")[["time", "mag", "depth", "place"]].reset_index(drop=True)
