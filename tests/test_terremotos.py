import numpy as np
import pandas as pd
import pytest

from terremotos import analisis, datos
from terremotos.informe import _num, _tabla


def crudo(**cambios):
    fila = {
        "id": "a", "time": "2024-01-01T07:10:09.476Z", "latitude": 37.5, "longitude": 137.2,
        "depth": 10.0, "mag": 7.5, "place": "Noto, Japan", "type": "earthquake",
    }
    return fila | cambios


def test_limpiar_quita_repetidos_nulos_y_lo_que_no_es_terremoto():
    df = datos.limpiar(
        pd.DataFrame([
            crudo(), crudo(), crudo(id="b", type="nuclear explosion"),
            crudo(id="c", mag=None), crudo(id="d", place=None, time="2023-01-01T00:00:00Z"),
        ])
    )
    assert df["id"].tolist() == ["d", "a"]
    assert df["place"].iloc[0] == "Lugar sin nombre"
    assert str(df["time"].dt.tz) == "UTC"


def test_valor_b_recupera_el_valor_simulado():
    # Exponencial con b = 1 desde 4,95, redondeada a décimas como el catálogo.
    rng = np.random.default_rng(0)
    mag = 4.95 + rng.exponential(1 / np.log(10), 50_000)
    b, error = analisis.valor_b(pd.DataFrame({"mag": mag.round(1)}), 5.0)
    assert b == pytest.approx(1.0, abs=0.02)
    assert 0 < error < 0.01


def test_frecuencia_acumulada():
    f = analisis.frecuencia_acumulada(pd.DataFrame({"mag": [5.0, 5.0, 5.1, 5.3]}))
    assert f["magnitud"].tolist() == [5.0, 5.1, 5.2, 5.3]
    assert f["acumulado"].tolist() == [4, 2, 1, 1]


def test_por_anio():
    df = pd.DataFrame({
        "time": pd.to_datetime(["2023-05-01", "2024-01-01", "2024-02-01"], utc=True),
        "mag": [5.0, 6.0, 7.0],
    })
    assert analisis.por_anio(df).values.tolist() == [[2023, 1, 5.0], [2024, 2, 7.0]]


def test_formato_y_escape():
    assert _num(17560) == "17.560"
    assert _num(1.049, 2) == "1,05"
    assert "<script>" not in _tabla(["x"], [["<script>"]])
