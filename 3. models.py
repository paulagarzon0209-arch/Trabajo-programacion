"""Modelos orientados a objetos para Software FJ."""

from abc import ABC, abstractmethod
import re
from typing import Optional

from exceptions import CalculoError, OperacionReservaError, ValidacionError


class EntidadBase(ABC):
    """Clase abstracta que representa entidades generales del sistema."""

    def __init__(self, id_entidad: str) -> None:
        if not isinstance(id_entidad, str) or not id_entidad.strip():
            raise ValidacionError("El identificador de la entidad debe ser un texto no vacío.")
        self._id_entidad = id_entidad.strip().upper()

    @property
    def id_entidad(self) -> str:
        """Retorna el identificador único de la entidad."""
        return self._id_entidad

    @abstractmethod
    def resumen(self) -> str:
        """Retorna un resumen legible de la entidad."""


class Cliente(EntidadBase):
    """Representa un cliente con datos encapsulados y validaciones estrictas."""

    def __init__(self, id_cliente: str, nombre: str, correo: str, telefono: str) -> None:
        super().__init__(id_cliente)
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ValidacionError("El nombre del cliente debe tener al menos 3 caracteres.")
        self._nombre = valor.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str) -> None:
        patron = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
        if not isinstance(valor, str) or not re.match(patron, valor.strip()):
            raise ValidacionError(f"Correo electrónico inválido: '{valor}'.")
        self._correo = valor.strip().lower()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        digitos = re.sub(r"\D", "", str(valor))
        if len(digitos) < 7 or len(digitos) > 15:
            raise ValidacionError(f"Teléfono inválido: '{valor}'. Debe contener entre 7 y 15 dígitos.")
        self._telefono = digitos

    def resumen(self) -> str:
        return f"Cliente [{self.id_entidad}] {self.nombre} | Correo: {self.correo} | Tel: {self.telefono}"


class Servicio(EntidadBase, ABC):
    """Clase abstracta base para los servicios ofrecidos por Software FJ."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_base: float, disponible: bool = True) -> None:
        super().__init__(id_servicio)
        if not isinstance(nombre, str) or len(nombre.strip()) < 3:
            raise ValidacionError("El nombre del servicio debe tener al menos 3 caracteres.")
        if not isinstance(tarifa_base, (int, float)) or tarifa_base <= 0:
            raise CalculoError("La tarifa base del servicio debe ser un número mayor que cero.")

        self._nombre = nombre.strip()
        self._tarifa_base = float(tarifa_base)
        self._disponible = bool(disponible)

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        return self._disponible

    @disponible.setter
    def disponible(self, estado: bool) -> None:
        self._disponible = bool(estado)

    @abstractmethod
    def validar_parametros(self, duracion_horas: int, **kwargs) -> None:
        """Valida parámetros específicos de cada servicio antes de operar."""

    @abstractmethod
    def describir(self) -> str:
        """Describe las características particulares del servicio."""

    @abstractmethod
    def _calcular_subtotal(self, duracion_horas: int, **kwargs) -> float:
        """Calcula el subtotal específico según las reglas del servicio."""

    def calcular_costo(
        self,
        duracion_horas: int,
        impuesto: float = 0.0,
        descuento: float = 0.0,
        **kwargs,
    ) -> float:
        """
        Método con variantes de cálculo (sobrecarga por parámetros opcionales):
        - Solo duración: calcular_costo(horas)
        - Con impuesto: calcular_costo(horas, impuesto=0.19)
        - Con impuesto y descuento: calcular_costo(horas, impuesto=0.19, descuento=0.10)
        """
        try:
            self.validar_parametros(duracion_horas, **kwargs)

            if not (0.0 <= impuesto < 1.0):
                raise CalculoError("El impuesto debe estar en el rango [0.0, 1.0).")
            if not (0.0 <= descuento < 1.0):
                raise CalculoError("El descuento debe estar en el rango [0.0, 1.0).")

            subtotal = self._calcular_subtotal(duracion_horas, **kwargs)
            if subtotal <= 0:
                raise CalculoError("El subtotal calculado no es válido.")

            total = subtotal * (1.0 - descuento) * (1.0 + impuesto)
            if total <= 0:
                raise CalculoError("El costo total calculado debe ser mayor que cero.")

            return round(total, 2)
        except CalculoError:
            raise
        except Exception as exc:
            raise CalculoError("Error inesperado durante el cálculo del costo del servicio.") from exc

    def resumen(self) -> str:
        estado_disp = "Disponible" if self._disponible else "No disponible"
        return f"Servicio [{self.id_entidad}] {self._nombre} | Base: ${self._tarifa_base:,.2f} | {estado_disp}"


class ReservaSala(Servicio):
    """Servicio especializado para reserva de salas de reuniones o capacitación."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        capacidad_personas: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(capacidad_personas, int) or capacidad_personas <= 0:
            raise ValidacionError("La capacidad de la sala debe ser un entero positivo.")
        self.capacidad_personas = capacidad_personas

    def validar_parametros(self, duracion_horas: int, **kwargs) -> None:
        asistentes: Optional[int] = kwargs.get("asistentes")
        if not isinstance(duracion_horas, int) or duracion_horas < 1 or duracion_horas > 12:
            raise ValidacionError("La reserva de sala debe tener una duración entre 1 y 12 horas.")
        if asistentes is not None:
            if not isinstance(asistentes, int) or asistentes <= 0:
                raise ValidacionError("El número de asistentes debe ser un entero positivo.")
            if asistentes > self.capacidad_personas:
                raise ValidacionError(
                    f"Los asistentes ({asistentes}) exceden la capacidad de la sala ({self.capacidad_personas})."
                )

    def _calcular_subtotal(self, duracion_horas: int, **kwargs) -> float:
        # Recargo del 15% si la duración supera las 4 horas
        recargo = 1.15 if duracion_horas > 4 else 1.0
        return self.tarifa_base * duracion_horas * recargo

    def describir(self) -> str:
        return f"Reserva de Sala '{self.nombre}' (Capacidad: {self.capacidad_personas} personas)."


class AlquilerEquipo(Servicio):
    """Servicio especializado para alquiler de equipos tecnológicos."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        unidades_disponibles: int,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(unidades_disponibles, int) or unidades_disponibles < 0:
            raise ValidacionError("Las unidades disponibles deben ser un entero mayor o igual a cero.")
        self.unidades_disponibles = unidades_disponibles

    def validar_parametros(self, duracion_horas: int, **kwargs) -> None:
        cantidad_equipos = kwargs.get("cantidad_equipos", 1)
        if not isinstance(duracion_horas, int) or duracion_horas < 1 or duracion_horas > 72:
            raise ValidacionError("El alquiler de equipos debe durar entre 1 y 72 horas.")
        if not isinstance(cantidad_equipos, int) or cantidad_equipos <= 0:
            raise ValidacionError("La cantidad de equipos a alquilar debe ser un entero positivo.")
        if cantidad_equipos > self.unidades_disponibles:
            raise ServicioNoDisponibleError(
                f"Solicitados {cantidad_equipos} equipos de '{self.nombre}', pero solo hay {self.unidades_disponibles}."
            )

    def _calcular_subtotal(self, duracion_horas: int, **kwargs) -> float:
        cantidad_equipos = kwargs.get("cantidad_equipos", 1)
        return self.tarifa_base * cantidad_equipos * duracion_horas

    def describir(self) -> str:
        return f"Alquiler de Equipo '{self.nombre}' (Stock: {self.unidades_disponibles} unidades)."


class AsesoriaEspecializada(Servicio):
    """Servicio especializado para asesorías técnicas o de arquitectura de software."""

    def __init__(
        self,
        id_servicio: str,
        nombre: str,
        tarifa_base: float,
        especialidad: str,
        disponible: bool = True,
    ) -> None:
        super().__init__(id_servicio, nombre, tarifa_base, disponible)
        if not isinstance(especialidad, str) or not especialidad.strip():
            raise ValidacionError("La especialidad de la asesoría es obligatoria.")
        self.especialidad = especialidad.strip()

    def validar_parametros(self, duracion_horas: int, **kwargs) -> None:
        if not isinstance(duracion_horas, int) or duracion_horas < 1 or duracion_horas > 20:
            raise ValidacionError("La asesoría especializada debe durar entre 1 y 20 horas.")

    def _calcular_subtotal(self, duracion_horas: int, **kwargs) -> float:
        # Tarifa plana inicial de setup + horas de asesoría
        costo_setup = 25000.0
        return costo_setup + (self.tarifa_base * duracion_horas)

    def describir(self) -> str:
        return f"Asesoría Especializada en {self.especialidad}: '{self.nombre}'."


class Reserva(EntidadBase):
    """Integra cliente, servicio, duración, costo y estado de una reserva."""

    ESTADOS_VALIDOS = {"PENDIENTE", "CONFIRMADA", "CANCELADA"}

    def __init__(
        self,
        id_reserva: str,
        cliente: Cliente,
        servicio: Servicio,
        duracion_horas: int,
        impuesto: float = 0.19,
        descuento: float = 0.0,
        **parametros_servicio,
    ) -> None:
        super().__init__(id_reserva)
        if not isinstance(cliente, Cliente):
            raise ValidacionError("Se requiere una instancia válida de Cliente.")
        if not isinstance(servicio, Servicio):
            raise ValidacionError("Se requiere una instancia válida de Servicio.")
        if not servicio.disponible:
            raise ServicioNoDisponibleError(f"El servicio '{servicio.nombre}' no está disponible.")

        # Valida parámetros específicos antes de fijar el costo
        servicio.validar_parametros(duracion_horas, **parametros_servicio)
        costo_calculado = servicio.calcular_costo(
            duracion_horas,
            impuesto=impuesto,
            descuento=descuento,
            **parametros_servicio,
        )

        self._cliente = cliente
        self._servicio = servicio
        self._duracion_horas = duracion_horas
        self._parametros_servicio = parametros_servicio
        self._costo_total = costo_calculado
        self._estado = "PENDIENTE"

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    @property
    def duracion_horas(self) -> int:
        return self._duracion_horas

    @property
    def costo_total(self) -> float:
        return self._costo_total

    @property
    def estado(self) -> str:
        return self._estado

    def confirmar(self) -> None:
        """Confirma la reserva si se encuentra en estado PENDIENTE."""
        if self._estado == "CANCELADA":
            raise OperacionReservaError(f"No se puede confirmar la reserva {self.id_reserva} porque está CANCELADA.")
        if self._estado == "CONFIRMADA":
            raise OperacionReservaError(f"La reserva {self.id_reserva} ya se encuentra CONFIRMADA.")

        # Si es alquiler de equipo, descuenta unidades disponibles
        if isinstance(self._servicio, AlquilerEquipo):
            cantidad = self._parametros_servicio.get("cantidad_equipos", 1)
            if cantidad > self._servicio.unidades_disponibles:
                raise ServicioNoDisponibleError("No hay suficiente stock al momento de confirmar.")
            self._servicio.unidades_disponibles -= cantidad

        self._estado = "CONFIRMADA"

    def cancelar(self) -> None:
        """Cancela la reserva y reintegra unidades si correspondía a alquiler de equipo."""
        if self._estado == "CANCELADA":
            raise OperacionReservaError(f"La reserva {self.id_reserva} ya está CANCELADA.")

        if self._estado == "CONFIRMADA" and isinstance(self._servicio, AlquilerEquipo):
            cantidad = self._parametros_servicio.get("cantidad_equipos", 1)
            self._servicio.unidades_disponibles += cantidad

        self._estado = "CANCELADA"

    def procesar(self, accion: str = "confirmar") -> str:
        """Procesa una acción sobre la reserva con manejo estructurado de excepciones."""
        accion_limpia = accion.strip().lower()
        try:
            if accion_limpia == "confirmar":
                self.confirmar()
            elif accion_limpia == "cancelar":
                self.cancelar()
            else:
                raise OperacionReservaError(f"Acción de reserva no reconocida: '{accion}'.")
        except SoftwareFJError as exc:
            raise OperacionReservaError(f"Fallo al procesar '{accion_limpia}' en {self.id_reserva}.") from exc
        else:
            return f"Reserva {self.id_reserva} procesada ({accion_limpia}) -> Estado actual: {self._estado}"
        finally:
            pass

    def resumen(self) -> str:
        return (
            f"Reserva [{self.id_reserva}] | Cliente: {self._cliente.nombre} | "
            f"Servicio: {self._servicio.nombre} ({self._duracion_horas}h) | "
            f"Total: ${self._costo_total:,.2f} | Estado: {self._estado}"
        )
