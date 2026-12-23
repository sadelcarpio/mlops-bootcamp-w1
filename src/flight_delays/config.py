"""Configuración central: rutas, meses y features."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
MODELS_DIR = PROJECT_ROOT / "models"

YEAR = 2026
TRAIN_MONTHS = [1, 2, 3, 4, 5, 6]  # enero - junio
VALID_MONTHS = [7, 8]  # julio - agosto (temporada alta de verano -> drift)

TARGET = "ArrDel15"

# Features conocidas ANTES del vuelo y que no dependen del calendario.
# Categóricas -> one-hot: el modelo aprende un peso para cada aerolínea, aeropuerto, día y hora.
# (La hora va como categoría porque el retraso sube durante el día y baja de noche: no es una recta.)
CATEGORICAL_FEATURES = ["Reporting_Airline", "Origin", "Dest", "DayOfWeek", "dep_hour", "arr_hour"]
NUMERIC_FEATURES = ["CRSElapsedTime", "Distance"]
FEATURES = CATEGORICAL_FEATURES + NUMERIC_FEATURES

# Columnas que solo se conocen DESPUÉS de que el vuelo sale/llega -> leakage.
LEAKAGE_COLUMNS = ["DepDelay", "DepDel15", "TaxiOut", "ArrDelay"]

# Dependientes de la fecha: no se usan como features.
TIME_DEPENDENT_COLUMNS = ["Month", "DayofMonth", "FlightDate"]
