# Where the Earth shakes

This interactive report covers earthquakes of magnitude 5.0 or above recorded from 2016 through 2025 in the public [USGS earthquake catalog](https://earthquake.usgs.gov/fdsnws/event/1/).

View the generated report in [`docs/index.html`](docs/index.html).

## Highlights

- **Map.** Explore 1,332 earthquakes of magnitude 6.0 or above by magnitude and depth.
- **Annual activity.** Counts ranged from 1,449 earthquakes in 2020 to 2,227 in 2021.
- **Gutenberg-Richter law.** Earthquake counts drop by a factor of about 14 for each one-unit increase in magnitude (b = 1.15 ± 0.01).
- **The ten largest earthquakes.** The magnitude 8.8 Kamchatka earthquake in 2025 tops the list.

## Methods

- The report downloads one year at a time because the service limits each query to 20,000 rows.
- It excludes events other than earthquakes, such as nuclear explosions.
- It estimates the b-value by maximum likelihood (Aki, 1965), correcting for magnitudes rounded to the nearest tenth.

**Limitations.** The catalog combines several magnitude scales and includes aftershocks, which account for some of the annual spikes. The standard error of the b-value reflects only sampling variability.

## Usage

You need Python 3.12 or later. Run these commands in PowerShell.

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m restless_earth.report
.venv\Scripts\python -m pytest
```

Use `--start`, `--end`, `--magnitude`, and `--map-magnitude` to set the year range and magnitude thresholds. The report caches downloaded data in `data/` for reuse.
