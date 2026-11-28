"""Controlador en memoria (sin base de datos) para Software FJ."""

from typing import Dict, List

from exceptions import CalculoError, OperacionReservaError, ServicioNoDisponibleError, SoftwareFJError, ValidacionError
from logger_config import configurar_logger
from models import Cliente, Reserva, Servicio


class SistemaGestionSoftwareFJ:
    """Gestiona clientes, servicios y reservas en memoria y registra eventos en log."""

    def __init__(self, log_path: str = "logs/software_fj.log") -> None:
        self.clientes: List[Cliente] = []
        self.servicios: List[Servicio] = []
        self.reservas: List[Reserva] = []
        self._indice_clientes: Dict[str, Cliente] = {}
        self._indice_servicios: Dict[str, Servicio] = {}
        self._indice_reservas: Dict[str, Reserva] = {}
        self.logger = configurar_logger(log_path)

    def registrar_cliente(self, cliente: Cliente) -> bool:
        """Registra un cliente en memoria aplicando try/except/else/finally."""
        exito = False
        try:
            if not isinstance(cliente, Cliente):
                raise ValidacionError("El objeto proporcionado no es una instancia válida de Cliente.")
            if cliente.id_entidad in self._indice_clientes:
                raise ValidacionError(f"Ya existe un cliente registrado con ID '{cliente.id_entidad}'.")
        except SoftwareFJError as exc:
            self.logger.error("Error al registrar cliente: %s", exc)
        except Exception as exc:
            error_encadenado = ValidacionError("Fallo inesperado al registrar cliente.") from exc
            self.logger.error("Error encadenado al registrar cliente: %s | Causa: %s", error_encadenado, exc)
        else:
            self.clientes.append(cliente)
            self._indice_clientes[cliente.id_entidad] = cliente
            self.logger.info("Cliente registrado correctamente: %s", cliente.resumen())
            exito = True
        finally:
            self.logger.debug("Finalizada operación registrar_cliente para ID=%s", getattr(cliente, "id_entidad", "N/A"))
        return exito

    def registrar_servicio(self, servicio: Servicio) -> bool:
        """Registra un servicio en memoria con manejo completo de excepciones."""
        exito = False
        try:
            if not isinstance(servicio, Servicio):
                raise ValidacionError("El objeto proporcionado no es una instancia válida de Servicio.")
            if servicio.id_entidad in self._indice_servicios:
                raise ValidacionError(f"Ya existe un servicio registrado con ID '{servicio.id_entidad}'.")
        except SoftwareFJError as exc:
            self.logger.error("Error al registrar servicio: %s", exc)
        except Exception as exc:
            error_encadenado = CalculoError("Fallo inesperado al registrar servicio.") from exc
            self.logger.error("Error encadenado al registrar servicio: %s | Causa: %s", error_encadenado, exc)
        else:
            self.servicios.append(servicio)
            self._indice_servicios[servicio.id_entidad] = servicio
            self.logger.info("Servicio registrado correctamente: %s", servicio.resumen())
            exito = True
        finally:
            self.logger.debug("Finalizada operación registrar_servicio para ID=%s", getattr(servicio, "id_entidad", "N/A"))
        return exito

    def crear_reserva(
        self,
        id_reserva: str,
        id_cliente: str,
        id_servicio: str,
        duracion_horas: int,
        impuesto: float = 0.19,
        descuento: float = 0.0,
        **parametros_servicio,
    ) -> bool:
        """Crea una reserva vinculando cliente y servicio existentes en memoria."""
        exito = False
        try:
            if id_reserva.strip().upper() in self._indice_reservas:
                raise OperacionReservaError(f"Ya existe una reserva con ID '{id_reserva}'.")

            cliente = self._indice_clientes.get(id_cliente.strip().upper())
            if cliente is None:
                raise ValidacionError(f"Cliente con ID '{id_cliente}' no encontrado en el sistema.")

            servicio = self._indice_servicios.get(id_servicio.strip().upper())
            if servicio is None:
                raise ServicioNoDisponibleError(f"Servicio con ID '{id_servicio}' no encontrado en el sistema.")

            reserva = Reserva(
                id_reserva=id_reserva,
                cliente=cliente,
                servicio=servicio,
                duracion_horas=duracion_horas,
                impuesto=impuesto,
                descuento=descuento,
                **parametros_servicio,
            )
        except (ValidacionError, ServicioNoDisponibleError, OperacionReservaError, CalculoError) as exc:
            self.logger.error("Error al crear reserva '%s': %s", id_reserva, exc)
        except Exception as exc:
            error_encadenado = OperacionReservaError(f"Error crítico creando reserva '{id_reserva}'.") from exc
            self.logger.error("Error encadenado al crear reserva: %s | Causa: %s", error_encadenado, exc)
        else:
            self.reservas.append(reserva)
            self._indice_reservas[reserva.id_entidad] = reserva
            self.logger.info("Reserva creada exitosamente: %s", reserva.resumen())
            exito = True
        finally:
            self.logger.debug("Finalizada operación crear_reserva para ID='%s'", id_reserva)
        return exito

    def procesar_reserva(self, id_reserva: str, accion: str = "confirmar") -> bool:
        """Confirma o cancela una reserva existente."""
        exito = False
        try:
            reserva = self._indice_reservas.get(id_reserva.strip().upper())
            if reserva is None:
                raise OperacionReservaError(f"No existe la reserva '{id_reserva}'.")
            mensaje = reserva.procesar(accion)
        except OperacionReservaError as exc:
            self.logger.error("Error al procesar reserva '%s': %s", id_reserva, exc)
        except Exception as exc:
            error_encadenado = OperacionReservaError(f"Fallo inesperado procesando reserva '{id_reserva}'.") from exc
            self.logger.error("Error encadenado al procesar reserva: %s | Causa: %s", error_encadenado, exc)
        else:
            self.logger.info(mensaje)
            exito = True
        finally:
            self.logger.debug("Finalizada operación procesar_reserva para ID='%s'", id_reserva)
        return exito
