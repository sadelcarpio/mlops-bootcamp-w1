# Curso MLOps · Semana 1: del notebook al script versionado

Caso de uso: predecir si un vuelo doméstico de EE. UU. llegará con 15+ minutos de retraso
(`ArrDel15`) usando los datos públicos de [BTS On-Time Performance](https://www.transtats.bts.gov).

- **Entrenamiento:** enero – junio 2026 (~3,4 M vuelos operados, 22 % con retraso)
- **Validación:** julio – agosto 2026 (~1,2 M vuelos, 27,6 % con retraso → drift de verano)

## Setup

Requisitos: [uv](https://docs.astral.sh/uv/) y git.

```bash
git clone <URL-del-repo> curso-mlops-w1
cd curso-mlops-w1
uv sync

# Descarga ene–ago 2026 (~250 MB, unos 5 minutos). Los datos NO van a git.
uv run python -m flight_delays.data --year 2026 --months 1 2 3 4 5 6 7 8
```

## Uso

```bash
# Entrenar la regresión logística con todos los vuelos de ene–jun (~25 s)
uv run python -m flight_delays.train
LOG_LEVEL=DEBUG uv run python -m flight_delays.train      # más detalle en el log
# Genera models/model.joblib, models/metrics.json y models/weights.csv (un peso por columna)

# Predecir un vuelo a partir del itinerario programado
uv run python -m flight_delays.predict --airline DL --origin ATL --dest LGA \
    --dep 1730 --arr 2000 --day-of-week 5 --elapsed 150 --distance 762
```

## Estructura

```
notebooks/01_exploracion.ipynb   exploración inicial y primer modelo
src/flight_delays/
├── config.py          rutas, meses, features: un solo lugar
├── data.py            descarga BTS → parquet y carga
├── preprocess.py      preprocess(df) -> X, y · build_features(df) compartida con inferencia
│                      log_new_categories: WARNING si aparecen aeropuertos nuevos
├── train.py           regresión logística, métricas, warning de drift
├── predict.py         predict(model, df)
└── logging_utils.py   configuración de logging (LOG_LEVEL)
data/  models/         ignorados por git
```

## Features

Diccionario completo de las 109 columnas de BTS (traducido y clasificado por uso):
[`docs/data_dictionary.md`](docs/data_dictionary.md).

| Grupo | Columnas | |
|---|---|---|
| Se usan | `Reporting_Airline`, `Origin`, `Dest`, `DayOfWeek`, hora de `CRSDepTime`, hora de `CRSArrTime`, `CRSElapsedTime`, `Distance` | Se conocen antes del vuelo (itinerario) |
| Leakage (excluidas) | `DepDelay`, `DepDel15`, `TaxiOut`, `ArrDelay`, … | Ocurren durante o después del vuelo |
| No usadas | `Month`, `DayofMonth`, `FlightDate` | Dependen de la fecha |

## Resultados de referencia (3,40 M vuelos de entrenamiento)

| Modelo | AUC train (ene–jun) | AUC valid (jul–ago) | Tasa real valid | Predicción media valid |
|---|---|---|---|---|
| Regresión logística | 0,664 | 0,690 | 27,6 % | 22,2 % |

El ranking se mantiene, pero las probabilidades quedan descalibradas en verano: el script lo
reporta con un `WARNING` de posible drift.

### Modelo

- Regresión logística con one-hot para aerolínea, aeropuertos, día de la semana y horas: el
  modelo aprende **un peso por categoría**. Positivo = más probabilidad de retraso que la
  categoría típica, a igualdad de lo demás (asociación, no causa).
- Las horas van como categorías porque el retraso sube durante el día y baja de noche (no es una recta).
- Aeropuertos o aerolíneas que no estaban en entrenamiento (p. ej. `DJT`, que aparece en agosto):
  `OneHotEncoder(handle_unknown="ignore")` evita que la predicción falle y `log_new_categories()`
  lo registra en el log.

## Flujo de trabajo en git

1. `git switch -c feature/<tu-nombre>`
2. Cambios pequeños → `git add -p` → `git commit`
3. `git push -u origin feature/<tu-nombre>` → abrir Pull Request
4. Revisión → merge (merge commit, squash o rebase)

## Notas

- BTS publica con 2–3 meses de retraso: en diciembre de 2026 lo último disponible es octubre.
  Los datos de diciembre (Navidad) estarán hacia fines de febrero o marzo de 2027.
