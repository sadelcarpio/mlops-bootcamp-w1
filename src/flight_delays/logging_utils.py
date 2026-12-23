"""Configuración de logging compartida por todos los scripts."""

import logging
import os

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(level: str | None = None) -> None:
    """Configura el logger raíz.

    El nivel se puede cambiar sin tocar código: LOG_LEVEL=DEBUG uv run python -m flight_delays.train
    """
    level = level or os.getenv("LOG_LEVEL", "INFO")
    logging.basicConfig(level=level.upper(), format=LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")
