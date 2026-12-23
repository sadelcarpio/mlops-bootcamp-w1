"""Preprocesamiento: una función de pandas, la misma para entrenamiento e inferencia."""

import logging

import pandas as pd

from flight_delays.config import FEATURES, TARGET

logger = logging.getLogger(__name__)


def hhmm_to_hour(col: pd.Series) -> pd.Series:
    """'0705' -> 7, '2400' -> 0."""
    return col.astype("string").str.zfill(4).str[:2].astype(int) % 24


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Construye la matriz de features a partir de columnas crudas de BTS.

    Solo usa información conocida antes del vuelo (itinerario programado).
    """
    X = pd.DataFrame(index=df.index)
    X["Reporting_Airline"] = df["Reporting_Airline"].astype(str)
    X["Origin"] = df["Origin"].astype(str)
    X["Dest"] = df["Dest"].astype(str)
    X["DayOfWeek"] = df["DayOfWeek"].astype(int)
    X["dep_hour"] = hhmm_to_hour(df["CRSDepTime"])
    X["arr_hour"] = hhmm_to_hour(df["CRSArrTime"])
    X["CRSElapsedTime"] = df["CRSElapsedTime"].astype(float)
    X["Distance"] = df["Distance"].astype(float)
    return X[FEATURES]


def preprocess(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Limpia datos de entrenamiento y devuelve (X, y)."""
    n0 = len(df)
    # Vuelos cancelados o desviados no tienen ArrDel15
    df = df[(df["Cancelled"] == 0) & (df["Diverted"] == 0)]
    df = df.dropna(subset=[TARGET, "CRSElapsedTime"])
    logger.info("Filas tras limpieza: %d de %d (%.1f%% descartadas)", len(df), n0, 100 * (1 - len(df) / n0))

    X = build_features(df)
    y = df[TARGET].astype(int)
    logger.info("Tasa de retraso (%s=1): %.2f%%", TARGET, 100 * y.mean())
    logger.debug("Features: %s", list(X.columns))
    return X, y


def log_new_categories(X_train: pd.DataFrame, X_new: pd.DataFrame) -> None:
    """Avisa si aparecen aerolíneas o aeropuertos que no estaban en entrenamiento.

    El modelo no se rompe (OneHotEncoder los ignora), pero conviene saberlo.
    """
    for col in ["Reporting_Airline", "Origin", "Dest"]:
        new = sorted(set(X_new[col]) - set(X_train[col]))
        if new:
            n_rows = X_new[col].isin(new).sum()
            logger.warning("%s: %d valores nuevos en %d filas (p. ej. %s)", col, len(new), n_rows, new[:5])
