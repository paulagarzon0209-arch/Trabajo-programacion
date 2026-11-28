"""Excepciones personalizadas para el sistema de Software FJ."""


class SoftwareFJError(Exception):
    """Excepción base del dominio de Software FJ."""


class ValidacionError(SoftwareFJError):
    """Se lanza cuando los datos o parámetros ingresados no cumplen las reglas."""


class ServicioNoDisponibleError(SoftwareFJError):
    """Se lanza cuando un servicio no está disponible o ya fue reservado en el rango."""


class OperacionReservaError(SoftwareFJError):
    """Se lanza ante transiciones de estado o acciones inválidas sobre una reserva."""


class CalculoError(SoftwareFJError):
    """Se lanza cuando ocurre un error o inconsistencia en cálculos de costos o tarifas."""
