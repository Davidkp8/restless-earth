"""Descarga y limpieza del catálogo de terremotos del USGS."""

from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"
COLUMNAS = ["id", "time", "latitude", "longitude", "depth", "mag", "place", "type"]


def descargar_anio(anio: int, magnitud_minima: float) -> pd.DataFrame:
    # Se pide año a año porque el servicio devuelve como mucho 20.000 filas.
    respuesta = requests.get(
        URL,
        params={
            "format": "csv",
            "starttime": f"{anio}-01-01",
            "endtime": f"{anio}-12-31T23:59:59.999",
            "minmagnitude": magnitud_minima,
            "orderby": "time-asc",
        },
        timeout=60,
    )
    respuesta.raise_for_status()
    return pd.read_csv(StringIO(respuesta.text))


def limpiar(crudo: pd.DataFrame) -> pd.DataFrame:
    """Deja solo terremotos con posición y magnitud, sin repetidos y en UTC."""
    df = crudo[COLUMNAS].copy()
    df["time"] = pd.to_datetime(df["time"], utc=True, format="ISO8601")
    df = df[df["type"] == "earthquake"]
    df = df.dropna(subset=["time", "latitude", "longitude", "depth", "mag"])
    df = df.drop_duplicates(subset="id").sort_values("time")
    df["place"] = df["place"].fillna("Lugar sin nombre")
    return df.drop(columns="type").reset_index(drop=True)


def cargar(desde: int, hasta: int, magnitud_minima: float, carpeta: Path) -> pd.DataFrame:
    """Lee la copia local si existe; si no, descarga y la guarda."""
    archivo = carpeta / f"terremotos_{desde}_{hasta}_m{magnitud_minima}.csv"
    if archivo.exists():
        return pd.read_csv(archivo, parse_dates=["time"])
    with ThreadPoolExecutor(max_workers=3) as grupo:
        partes = list(
            grupo.map(lambda a: descargar_anio(a, magnitud_minima), range(desde, hasta + 1))
        )
    df = limpiar(pd.concat(partes, ignore_index=True))
    carpeta.mkdir(parents=True, exist_ok=True)
    df.to_csv(archivo, index=False)
    return df
