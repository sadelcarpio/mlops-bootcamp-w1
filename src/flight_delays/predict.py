"""Inferencia: misma función de features que en entrenamiento, aplicada a vuelos nuevos.

Uso (un vuelo, con datos del itinerario programado):
    uv run python -m flight_delays.predict --airline DL --origin ATL --dest LGA \\
        --dep 1730 --arr 2000 --day-of-week 5 --elapsed 150 --distance 762
"""

import argparse
import logging
from pathlib import Path

import joblib
import pandas as pd

from flight_delays.config import MODELS_DIR
from flight_delays.logging_utils import setup_logging
from flight_delays.preprocess import build_features

logger = logging.getLogger(__name__)


def load_model(models_dir: Path = MODELS_DIR):
    path = models_dir / "model.joblib"
    logger.info("Cargando modelo %s", path)
    return joblib.load(path)


def predict(model, df: pd.DataFrame) -> pd.Series:
    """Devuelve la probabilidad de llegar con >=15 min de retraso para cada fila."""
    X = build_features(df)
    proba = model.predict_proba(X)[:, 1]
    logger.info("Predicciones: %d vuelos, prob. media=%.3f", len(X), proba.mean())
    return pd.Series(proba, index=df.index, name="p_delay")


def main() -> None:
    parser = argparse.ArgumentParser(description="Predice retraso para un vuelo")
    parser.add_argument("--airline", required=True)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--dest", required=True)
    parser.add_argument("--dep", required=True, help="Hora programada de salida HHMM")
    parser.add_argument("--arr", required=True, help="Hora programada de llegada HHMM")
    parser.add_argument("--day-of-week", type=int, required=True, help="1=lunes ... 7=domingo")
    parser.add_argument("--elapsed", type=float, required=True, help="Duración programada (min)")
    parser.add_argument("--distance", type=float, required=True, help="Distancia (millas)")
    args = parser.parse_args()

    setup_logging()
    model = load_model()
    flight = pd.DataFrame(
        [
            {
                "Reporting_Airline": args.airline,
                "Origin": args.origin,
                "Dest": args.dest,
                "CRSDepTime": args.dep,
                "CRSArrTime": args.arr,
                "DayOfWeek": args.day_of_week,
                "CRSElapsedTime": args.elapsed,
                "Distance": args.distance,
            }
        ]
    )
    p = predict(model, flight).iloc[0]
    print(f"{args.airline} {args.origin}->{args.dest} {args.dep}: P(retraso >= 15 min) = {p:.1%}")


if __name__ == "__main__":
    main()
