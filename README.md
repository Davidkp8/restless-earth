# Dónde tiembla la Tierra

Informe interactivo con los terremotos de magnitud 5 o más registrados entre 2016 y 2025, a partir del catálogo público del [USGS](https://earthquake.usgs.gov/fdsnws/event/1/).

El informe ya generado está en [`docs/index.html`](docs/index.html).

## Qué muestra

- **Mapa** de los 1.332 terremotos de magnitud 6 o más, por tamaño y profundidad.
- **Actividad por año:** de 1.449 terremotos en 2020 a 2.227 en 2021.
- **Ley de Gutenberg-Richter:** cada grado más de magnitud supone unas 14 veces menos terremotos (valor b = 1,15 ± 0,01).
- **Los diez mayores**, con el de Kamchatka de 2025 (8,8) en cabeza.

## Método

- Se descargan los datos año a año, porque el servicio limita cada consulta a 20.000 filas.
- Se descartan los eventos que no son terremotos, como las explosiones nucleares.
- El valor b se estima por máxima verosimilitud (Aki, 1965), corrigiendo el redondeo de las magnitudes a décimas.

**Limitaciones:** el catálogo mezcla distintas escalas de magnitud, e incluye réplicas, que explican parte de los picos anuales. El error de b solo recoge el azar del muestreo, no estas diferencias.

## Uso

Necesitas Python 3.12 o posterior. En PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m terremotos.informe
.venv\Scripts\python -m pytest
```

Opciones: `--desde`, `--hasta`, `--magnitud` y `--magnitud-mapa`. Los datos se guardan en `data/` para no volver a descargarlos.
