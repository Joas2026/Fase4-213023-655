# -*- coding: utf-8 -*-
# Archivo: main.py
# Archivo principal: ejecuta una simulación de 14 operaciones del sistema Software FJ.

from modelos import (AlquilerEquipo, AsesoriaEspecializada, Cliente, Reserva,
                     ReservaSala)  # Trae las clases que vamos a usar
from registro import log  # Trae el registro de eventos (archivo de logs)


# El gestor guarda las listas de clientes, servicios y reservas (no usamos base de datos)
class GestorFJ:
    def __init__(self):  # Se ejecuta al crear el gestor
        self.clientes = []  # Lista vacía de clientes
        self.servicios = []  # Lista vacía de servicios
        self.reservas = []  # Lista vacía de reservas

    def registrar_cliente(self, nombre, correo, telefono):  # Intenta registrar un cliente
        try:  # Intenta crear el cliente
            cliente = Cliente(nombre, correo, telefono)
        except Exception as error:  # Si algo falla, atrapa el error y el programa sigue
            log.error("Registro de cliente fallido: %s", error)  # Anota el error en el log
            print(f"  [ERROR] {error}")  # Muestra el error en pantalla
        else:  # Si NO hubo error
            self.clientes.append(cliente)  # Agrega el cliente a la lista
            log.info("Cliente registrado: %s", cliente.describir())  # Anota el éxito en el log
            print(f"  [OK] {cliente.describir()}")  # Muestra el éxito en pantalla
            return cliente  # Devuelve el cliente creado

    def crear_servicio(self, clase, *datos):  # Intenta crear un servicio del tipo indicado
        try:  # Intenta crear el servicio
            servicio = clase(*datos)
        except Exception as error:  # Si algo falla, atrapa el error y el programa sigue
            log.error("Creación de servicio fallida (%s): %s", clase.__name__, error)  # Anota el error
            print(f"  [ERROR] {error}")  # Muestra el error
        else:  # Si NO hubo error
            self.servicios.append(servicio)  # Agrega el servicio a la lista
            log.info("Servicio creado: %s", servicio.describir())  # Anota el éxito
            print(f"  [OK] {servicio.describir()}")  # Muestra el éxito
            return servicio  # Devuelve el servicio creado

    def crear_reserva(self, cliente, servicio, horas, impuesto=0.0, descuento=0.0):  # Intenta hacer una reserva
        try:  # Intenta crear, confirmar y procesar la reserva
            reserva = Reserva(cliente, servicio, horas)
            reserva.confirmar()
            costo = reserva.procesar(impuesto, descuento)
        except Exception as error:  # Si algo falla, atrapa el error y el programa sigue
            causa = f" (causa: {error.__cause__})" if error.__cause__ else ""  # Muestra la causa original si existe
            log.error("Reserva fallida: %s%s", error, causa)  # Anota el error
            print(f"  [ERROR] {error}{causa}")  # Muestra el error
        else:  # Si NO hubo error
            self.reservas.append(reserva)  # Agrega la reserva a la lista
            print(f"  [OK] {reserva.describir()} | costo final: ${costo}")  # Muestra el éxito
            return reserva  # Devuelve la reserva creada
        finally:  # Se ejecuta siempre
            log.info("Operación de reserva finalizada.")  # Anota que terminó

    def cancelar_reserva(self, reserva):  # Cancela una reserva y luego intenta procesarla
        try:  # Intenta cancelar y procesar
            reserva.cancelar()
            reserva.procesar()  # Debe fallar: una reserva cancelada no se procesa
        except Exception as error:  # Atrapa cualquier error
            log.error("Operación no permitida: %s", error)  # Anota el error
            print(f"  [ERROR] {error}")  # Muestra el error


def simulacion():  # Ejecuta las 14 operaciones de prueba
    gestor = GestorFJ()  # Crea el gestor
    log.info("=== Inicio de la simulación ===")  # Anota el inicio

    print("1. Cliente válido")
    ana = gestor.registrar_cliente("Ana Pérez", "ana@correo.com", "3001234567")
    print("2. Cliente con correo inválido")
    gestor.registrar_cliente("Pedro Gómez", "pedro-correo", "3001112233")
    print("3. Cliente con nombre vacío")
    gestor.registrar_cliente("  ", "x@correo.com", "3001112233")
    print("4. Cliente válido")
    luis = gestor.registrar_cliente("Luis Mora", "luis@correo.com", "3109876543")

    print("5. Sala válida")
    sala = gestor.crear_servicio(ReservaSala, "Sala Norte", 50000, 12)
    print("6. Sala con tarifa negativa")
    gestor.crear_servicio(ReservaSala, "Sala Sur", -10, 8)
    print("7. Equipo válido")
    equipo = gestor.crear_servicio(AlquilerEquipo, "Proyector HD", 15000, 30000)
    print("8. Asesoría válida")
    asesoria = gestor.crear_servicio(AsesoriaEspecializada, "Asesoría Python", 80000, "Programación", "senior")

    print("9. Reserva válida con IVA del 19 %")
    reserva1 = gestor.crear_reserva(ana, sala, 3, impuesto=0.19)
    print("10. Reserva con duración inválida (20 horas)")
    gestor.crear_reserva(ana, sala, 20)
    print("11. Reserva de un servicio no disponible")
    equipo.disponible = False  # Marca el equipo como no disponible
    gestor.crear_reserva(luis, equipo, 5)
    print("12. Reserva con descuento del 10 %")
    gestor.crear_reserva(luis, asesoria, 2, descuento=0.10)
    print("13. Reserva sin cliente (parámetro faltante)")
    gestor.crear_reserva(None, sala, 2)
    print("14. Cancelar y luego procesar una reserva")
    gestor.cancelar_reserva(reserva1)

    print("\n--- Resumen ---")
    print(f"Clientes: {len(gestor.clientes)} | Servicios: {len(gestor.servicios)} | Reservas: {len(gestor.reservas)}")
    print("Los errores quedaron registrados en 'software_fj.log'.")
    log.info("=== Fin de la simulación ===")  # Anota el fin


if __name__ == "__main__":  # Solo ejecuta si se corre este archivo directamente
    simulacion()