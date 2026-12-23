"""Descarga y carga de datos BTS On-Time Performance.

Fuente: https://www.transtats.bts.gov (Reporting Carrier On-Time Performance, 1987-present).
BTS publica cada mes con ~2-3 meses de retraso.

Uso:
    uv run python -m flight_delays.data --year 2026 --months 1 2 3 4 5 6 7 8
"""

import argparse
import io
import logging
import time
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

from flight_delays.config import RAW_DATA_DIR
from flight_delays.logging_utils import setup_logging

logger = logging.getLogger(__name__)

BTS_URL = (
    "https://transtats.bts.gov/PREZIP/"
    "On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{year}_{month}.zip"
)

# Solo guardamos un subconjunto de las ~110 columnas.
# Incluye algunas columnas posteriores al vuelo (DepDelay, ArrDelay, ...) para análisis;
# preprocess() no las usa como features.
COLUMNS = [
    "FlightDate", "Month", "DayofMonth", "DayOfWeek",
    "Reporting_Airline", "Flight_Number_Reporting_Airline", "Tail_Number",
    "Origin", "OriginState", "Dest", "DestState",
    "CRSDepTime", "CRSArrTime", "CRSElapsedTime", "Distance",
    "DepDelay", "DepDel15", "TaxiOut", "ArrDelay", "ArrDel15",
    "Cancelled", "Diverted",
]

DTYPES = {
    "Reporting_Airline": "category",
    "Origin": "category",
    "Dest": "category",
    "OriginState": "category",
    "DestState": "category",
    "CRSDepTime": "string",
    "CRSArrTime": "string",
    "Flight_Number_Reporting_Airline": "string",
    "Tail_Number": "string",
}


def raw_path(year: int, month: int, data_dir: Path = RAW_DATA_DIR) -> Path:
    return data_dir / f"bts_{year}_{month:02d}.parquet"


def download_month(year: int, month: int, data_dir: Path = RAW_DATA_DIR, force: bool = False) -> Path:
    """Descarga un mes de BTS y lo guarda como parquet (solo COLUMNS)."""
    out = raw_path(year, month, data_dir)
    if out.exists() and not force:
        logger.info("Ya existe %s, se omite la descarga", out)
        return out

    url = BTS_URL.format(year=year, month=month)
    logger.info("Descargando %d-%02d desde %s", year, month, url)
    start = time.perf_counter()
    with urllib.request.urlopen(url, timeout=300) as resp:
        payload = resp.read()
    logger.info("Descargados %.1f MB en %.1fs", len(payload) / 1e6, time.perf_counter() - start)

    with zipfile.ZipFile(io.BytesIO(payload)) as zf:
        csv_name = next(n for n in zf.namelist() if n.endswith(".csv"))
        with zf.open(csv_name) as f:
            df = pd.read_csv(f, usecols=COLUMNS, dtype=DTYPES, parse_dates=["FlightDate"])

    data_dir.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out, index=False)
    logger.info("Guardado %s (%d filas)", out, len(df))
    return out


def load_months(year: int, months: list[int], data_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Carga varios meses ya descargados en un solo DataFrame."""
    frames = []
    for month in months:
        path = raw_path(year, month, data_dir)
        if not path.exists():
            raise FileNotFoundError(
                f"No existe {path}. Ejecuta: uv run python -m flight_delays.data --year {year} --months {month}"
            )
        frames.append(pd.read_parquet(path))
    df = pd.concat(frames, ignore_index=True)
    # concat de categorías distintas por mes -> object; volvemos a category
    for col in ("Reporting_Airline", "Origin", "Dest", "OriginState", "DestState"):
        df[col] = df[col].astype("category")
    logger.info("Cargados %d meses de %d: %d filas", len(months), year, len(df))
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Descarga datos BTS On-Time Performance")
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument("--months", type=int, nargs="+", default=list(range(1, 9)))
    parser.add_argument("--force", action="store_true", help="Re-descargar aunque exista")
    args = parser.parse_args()

    setup_logging()
    for month in args.months:
        download_month(args.year, month, force=args.force)


if __name__ == "__main__":
    main()
