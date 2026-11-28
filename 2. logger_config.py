"""Configuración del archivo de logs para eventos y errores."""

import logging
from pathlib import Path


def configurar_logger(log_path: str = "logs/software_fj.log") -> logging.Logger:
    """Configura y devuelve un logger que escribe en archivo y consola."""
    ruta = Path(log_path)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("SoftwareFJLogger")
    logger.setLevel(logging.INFO)

    # Evita duplicar handlers si se vuelve a invocar
    if not logger.handlers:
        formato = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        file_handler = logging.FileHandler(ruta, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formato)

        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(logging.WARNING)
        stream_handler.setFormatter(formato)

        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)

    return logger
