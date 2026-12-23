# Diccionario de datos: BTS Reporting Carrier On-Time Performance (1987–presente)

Fuente: `readme.html` incluido en cada archivo mensual de
[transtats.bts.gov](https://www.transtats.bts.gov) (traducido y anotado).
Un registro = un vuelo doméstico de una aerolínea que reporta a BTS. Horas en **hora local**, formato `hhmm`.

**Columnas de uso:**

| Marca | Significado |
|---|---|
| 🎯 Target | Lo que predecimos |
| 🟢 Feature | Se usa en el modelo (se conoce antes del vuelo) |
| 🔴 Leakage | Solo se conoce durante o después del vuelo: **nunca** como feature |
| 🟡 Tiempo | Depende de la fecha: no se usa como feature |
| 🔵 Filtro | Se usa para limpiar filas, no como feature |
| ⚪ No usada | Identificador, redundante o casi siempre vacía |

La columna **¿Antes?** indica si el valor se conoce antes de que salga el vuelo.
Las marcadas con ✔ en **Raw** son las que guarda `flight_delays.data` en `data/raw/` (las demás se descartan al descargar).

## Fecha

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `Year` | Año | Sí | 🟡 Tiempo | |
| `Quarter` | Trimestre (1–4) | Sí | 🟡 Tiempo | |
| `Month` | Mes | Sí | 🟡 Tiempo | ✔ |
| `DayofMonth` | Día del mes | Sí | 🟡 Tiempo | ✔ |
| `DayOfWeek` | Día de la semana (1 = lunes … 7 = domingo) | Sí | 🟢 Feature | ✔ |
| `FlightDate` | Fecha del vuelo (yyyy-mm-dd) | Sí | 🟡 Tiempo (se usa para el split temporal) | ✔ |

## Aerolínea y avión

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `Reporting_Airline` | Código único de la aerolínea. Si un código fue usado por varias aerolíneas, las anteriores llevan sufijo numérico, p. ej. PA, PA(1). Recomendado para análisis entre años | Sí | 🟢 Feature | ✔ |
| `DOT_ID_Reporting_Airline` | ID asignado por el DOT a una aerolínea única (mismo certificado DOT, sin importar código o nombre) | Sí | ⚪ Redundante | |
| `IATA_CODE_Reporting_Airline` | Código IATA de la aerolínea; puede haberse reutilizado en el tiempo, no siempre es único | Sí | ⚪ Redundante | |
| `Tail_Number` | Matrícula del avión | Casi siempre* | ⚪ No usada (útil para features de rotación del avión) | ✔ |
| `Flight_Number_Reporting_Airline` | Número de vuelo | Sí | ⚪ No usada (identificador) | ✔ |

\* La matrícula puede cambiar a último momento si hay un cambio de avión.

## Aeropuerto de origen

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `OriginAirportID` | ID DOT del aeropuerto, estable aunque cambie el código IATA. Recomendado para análisis entre años | Sí | ⚪ Redundante con `Origin` | |
| `OriginAirportSeqID` | ID DOT del aeropuerto en un momento dado (nombre o coordenadas pueden cambiar) | Sí | ⚪ Redundante | |
| `OriginCityMarketID` | ID DOT del mercado de la ciudad; agrupa aeropuertos que sirven a la misma ciudad | Sí | ⚪ No usada (posible feature) | |
| `Origin` | Código del aeropuerto de origen (p. ej. ATL) | Sí | 🟢 Feature | ✔ |
| `OriginCityName` | Ciudad de origen | Sí | ⚪ Redundante | |
| `OriginState` | Código del estado de origen | Sí | ⚪ No usada | ✔ |
| `OriginStateFips` | Código FIPS del estado de origen | Sí | ⚪ Redundante | |
| `OriginStateName` | Nombre del estado de origen | Sí | ⚪ Redundante | |
| `OriginWac` | World Area Code del origen | Sí | ⚪ Redundante | |

## Aeropuerto de destino

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `DestAirportID` | ID DOT del aeropuerto de destino, estable entre años | Sí | ⚪ Redundante con `Dest` | |
| `DestAirportSeqID` | ID DOT del aeropuerto de destino en un momento dado | Sí | ⚪ Redundante | |
| `DestCityMarketID` | ID DOT del mercado de la ciudad de destino | Sí | ⚪ No usada (posible feature) | |
| `Dest` | Código del aeropuerto de destino | Sí | 🟢 Feature | ✔ |
| `DestCityName` | Ciudad de destino | Sí | ⚪ Redundante | |
| `DestState` | Código del estado de destino | Sí | ⚪ No usada | ✔ |
| `DestStateFips` | Código FIPS del estado de destino | Sí | ⚪ Redundante | |
| `DestStateName` | Nombre del estado de destino | Sí | ⚪ Redundante | |
| `DestWac` | World Area Code del destino | Sí | ⚪ Redundante | |

## Salida

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `CRSDepTime` | Hora **programada** de salida (CRS = sistema de reservas), hhmm | Sí | 🟢 Feature (→ `dep_hour`) | ✔ |
| `DepTime` | Hora **real** de salida, hhmm | No | 🔴 Leakage | |
| `DepDelay` | Minutos entre salida programada y real; negativo si salió antes | No | 🔴 Leakage | ✔ |
| `DepDelayMinutes` | Igual que `DepDelay`, con salidas adelantadas = 0 | No | 🔴 Leakage | |
| `DepDel15` | Indicador de salida con 15+ min de retraso (1 = sí) | No | 🔴 Leakage | ✔ |
| `DepartureDelayGroups` | Retraso de salida en intervalos de 15 min (hasta 180) | No | 🔴 Leakage | |
| `DepTimeBlk` | Franja horaria de la salida programada (intervalos de 1 h) | Sí | ⚪ Redundante con `dep_hour` | |
| `TaxiOut` | Minutos de rodaje desde la puerta hasta el despegue | No | 🔴 Leakage | ✔ |
| `WheelsOff` | Hora de despegue (ruedas arriba), hhmm | No | 🔴 Leakage | |

## Llegada

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `WheelsOn` | Hora de aterrizaje (ruedas abajo), hhmm | No | 🔴 Leakage | |
| `TaxiIn` | Minutos de rodaje desde el aterrizaje hasta la puerta | No | 🔴 Leakage | |
| `CRSArrTime` | Hora **programada** de llegada, hhmm | Sí | 🟢 Feature (→ `arr_hour`) | ✔ |
| `ArrTime` | Hora **real** de llegada, hhmm | No | 🔴 Leakage | |
| `ArrDelay` | Minutos entre llegada programada y real; negativo si llegó antes | No | 🔴 Leakage (es el target sin umbral) | ✔ |
| `ArrDelayMinutes` | Igual que `ArrDelay`, con llegadas adelantadas = 0 | No | 🔴 Leakage | |
| `ArrDel15` | Indicador de llegada con 15+ min de retraso (1 = sí) | No | 🎯 **Target** | ✔ |
| `ArrivalDelayGroups` | Retraso de llegada en intervalos de 15 min (hasta 180) | No | 🔴 Leakage | |
| `ArrTimeBlk` | Franja horaria de la llegada programada (intervalos de 1 h) | Sí | ⚪ Redundante con `arr_hour` | |

## Cancelaciones y desvíos

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `Cancelled` | Vuelo cancelado (1 = sí). `ArrDel15` queda vacío | No | 🔵 Filtro | ✔ |
| `CancellationCode` | Motivo de la cancelación (A = aerolínea, B = clima, C = sistema aéreo nacional, D = seguridad) | No | 🔴 Leakage | |
| `Diverted` | Vuelo desviado (1 = sí). `ArrDel15` queda vacío | No | 🔵 Filtro | ✔ |

## Duración y distancia

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `CRSElapsedTime` | Duración **programada** del vuelo, en minutos | Sí | 🟢 Feature | ✔ |
| `ActualElapsedTime` | Duración real (puerta a puerta), en minutos | No | 🔴 Leakage | |
| `AirTime` | Tiempo en el aire, en minutos | No | 🔴 Leakage | |
| `Flights` | Número de vuelos (siempre 1) | Sí | ⚪ No usada | |
| `Distance` | Distancia entre aeropuertos, en millas | Sí | 🟢 Feature | ✔ |
| `DistanceGroup` | Distancia en intervalos de 250 millas | Sí | ⚪ Redundante con `Distance` | |

## Causas del retraso (solo vuelos con retraso de llegada de 15+ min)

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `CarrierDelay` | Minutos de retraso atribuibles a la aerolínea (mantenimiento, tripulación, etc.) | No | 🔴 Leakage | |
| `WeatherDelay` | Minutos de retraso por clima severo | No | 🔴 Leakage | |
| `NASDelay` | Minutos de retraso por el sistema aéreo nacional (tráfico, clima no severo, operación del aeropuerto) | No | 🔴 Leakage | |
| `SecurityDelay` | Minutos de retraso por seguridad (evacuaciones, filas de control) | No | 🔴 Leakage | |
| `LateAircraftDelay` | Minutos de retraso porque el avión llegó tarde de su vuelo anterior | No | 🔴 Leakage | |

## Regresos a puerta

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `FirstDepTime` | Primera hora de salida de la puerta en el origen (si hubo regreso a puerta) | No | 🔴 Leakage | |
| `TotalAddGTime` | Tiempo total fuera de la puerta en regresos a puerta o vuelos cancelados | No | 🔴 Leakage | |
| `LongestAddGTime` | Tiempo más largo fuera de la puerta en regresos a puerta o vuelos cancelados | No | 🔴 Leakage | |

## Vuelos desviados

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `DivAirportLandings` | Número de aterrizajes en aeropuertos alternos | No | 🔴 Leakage | |
| `DivReachedDest` | El vuelo desviado llegó finalmente a su destino (1 = sí) | No | 🔴 Leakage | |
| `DivActualElapsedTime` | Duración real del vuelo desviado que llegó a destino; `ActualElapsedTime` queda vacío en desvíos | No | 🔴 Leakage | |
| `DivArrDelay` | Retraso de llegada del vuelo desviado que llegó a destino; `ArrDelay` queda vacío en desvíos | No | 🔴 Leakage | |
| `DivDistance` | Distancia entre el destino programado y el último aeropuerto alterno (0 si llegó a destino) | No | 🔴 Leakage | |

Para cada desvío N = 1 … 5 hay 8 columnas (40 en total), casi siempre vacías:

| Columna | Definición | ¿Antes? | Uso | Raw |
|---|---|---|---|---|
| `DivNAirport` | Código del aeropuerto alterno N | No | ⚪ No usada | |
| `DivNAirportID` | ID DOT del aeropuerto alterno N (clave única del aeropuerto) | No | ⚪ No usada | |
| `DivNAirportSeqID` | ID DOT del aeropuerto alterno N en un momento dado | No | ⚪ No usada | |
| `DivNWheelsOn` | Hora de aterrizaje en el aeropuerto alterno N, hhmm | No | ⚪ No usada | |
| `DivNTotalGTime` | Tiempo total en tierra fuera de la puerta en el aeropuerto alterno N | No | ⚪ No usada | |
| `DivNLongestGTime` | Tiempo más largo en tierra fuera de la puerta en el aeropuerto alterno N | No | ⚪ No usada | |
| `DivNWheelsOff` | Hora de despegue desde el aeropuerto alterno N, hhmm | No | ⚪ No usada | |
| `DivNTailNum` | Matrícula del avión en el aeropuerto alterno N | No | ⚪ No usada | |

## Features derivadas (en `preprocess.py`)

| Feature | Cómo se calcula |
|---|---|
| `dep_hour` | Primeros 2 dígitos de `CRSDepTime` (`2400` → 0) |
| `arr_hour` | Primeros 2 dígitos de `CRSArrTime` (`2400` → 0) |
