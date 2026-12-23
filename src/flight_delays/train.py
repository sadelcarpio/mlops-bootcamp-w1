"""Entrenamiento: regresión logística para predecir retrasos de vuelos.

Uso:
    uv run python -m flight_delays.train
    uv run python -m flight_delays.train --sample 200000   # prueba rápida con una muestra
    LOG_LEVEL=DEBUG uv run python -m flight_delays.train
"""

import argparse
import json
import logging
import time

import joblib
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from flight_delays.config import (
    CATEGORICAL_FEATURES,
    MODELS_DIR,
    NUMERIC_FEATURES,
    TRAIN_MONTHS,
    VALID_MONTHS,
    YEAR,
)
from flight_delays.data import load_months
from flight_delays.logging_utils import setup_logging
from flight_delays.preprocess import log_new_categories, preprocess

logger = logging.getLogger(__name__)

SEED = 42


def build_model():
    """One-hot para las categóricas, escalado para los números y regresión logística."""
    return make_pipeline(
        make_column_transformer(
            # handle_unknown="ignore": un aeropuerto nuevo no rompe la predicción
            # min_frequency=100: categorías con menos de 100 vuelos se agrupan en "otras"
            (OneHotEncoder(handle_unknown="ignore", min_frequency=100), CATEGORICAL_FEATURES),
            (StandardScaler(), NUMERIC_FEATURES),
        ),
        LogisticRegression(max_iter=1000),
    )


def log_features(model) -> pd.DataFrame:
    """Muestra qué entra al modelo y devuelve un peso por columna (después del one-hot)."""
    columns = model[0].get_feature_names_out()
    encoder = model[0].named_transformers_["onehotencoder"]
    for feature, categories in zip(CATEGORICAL_FEATURES, encoder.categories_):
        n_columns = sum(c.startswith(f"onehotencoder__{feature}_") for c in columns)
        logger.info("Feature categórica %-18s -> %3d valores vistos, %3d columnas", feature, len(categories), n_columns)
    for feature in NUMERIC_FEATURES:
        logger.info("Feature numérica   %-18s -> escalada, 1 columna", feature)
    logger.info("Los valores con menos de 100 vuelos comparten una columna 'infrequent'")

    weights = pd.DataFrame({"columna": columns, "peso": model[-1].coef_[0]})
    weights["columna"] = weights["columna"].str.replace(r"^(onehotencoder|standardscaler)__", "", regex=True)
    weights = weights.sort_values("peso", ascending=False)
    logger.info("Total: %d columnas de entrada a la regresión logística", len(weights))
    logger.info("Más asociadas a retraso:\n%s", weights.head(5).to_string(index=False))
    logger.info("Más asociadas a llegar a tiempo:\n%s", weights.tail(5).to_string(index=False))
    return weights


def evaluate(model, X: pd.DataFrame, y: pd.Series, name: str) -> dict:
    proba = model.predict_proba(X)[:, 1]
    metrics = {
        "roc_auc": round(roc_auc_score(y, proba), 4),
        "positive_rate": round(float(y.mean()), 4),
        "mean_pred": round(float(proba.mean()), 4),
    }
    logger.info("[%s] %s", name, metrics)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Entrena el modelo de retrasos")
    parser.add_argument("--sample", type=int, default=500_000, help="Usar solo N filas al azar, para pruebas rápidas (0 = todas)")
    args = parser.parse_args()

    setup_logging()
    logger.info("train=%s | valid=%s | año=%d", TRAIN_MONTHS, VALID_MONTHS, YEAR)

    X_train, y_train = preprocess(load_months(YEAR, TRAIN_MONTHS))
    X_valid, y_valid = preprocess(load_months(YEAR, VALID_MONTHS))

    if args.sample and args.sample < len(X_train):
        X_train = X_train.sample(args.sample, random_state=SEED)
        y_train = y_train.loc[X_train.index]
        logger.info("Muestreo de entrenamiento: %d filas", len(X_train))

    log_new_categories(X_train, X_valid)

    model = build_model()
    start = time.perf_counter()
    model.fit(X_train, y_train)
    logger.info("Entrenamiento completado en %.1fs", time.perf_counter() - start)
    weights = log_features(model)

    metrics = {
        "train": evaluate(model, X_train, y_train, "train ene-jun"),
        "valid": evaluate(model, X_valid, y_valid, "valid jul-ago"),
    }
    if metrics["valid"]["positive_rate"] - metrics["valid"]["mean_pred"] > 0.03:
        logger.warning(
            "El modelo subestima los retrasos en validación (pred=%.3f vs real=%.3f): posible drift",
            metrics["valid"]["mean_pred"],
            metrics["valid"]["positive_rate"],
        )

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODELS_DIR / "model.joblib"
    joblib.dump(model, model_path)
    (MODELS_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
    weights.to_csv(MODELS_DIR / "weights.csv", index=False)
    logger.info("Modelo guardado en %s", model_path)


if __name__ == "__main__":
    main()
