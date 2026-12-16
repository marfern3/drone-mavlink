import time
from pymavlink import mavutil
import math

# --- Conexión ---
conexion = mavutil.mavlink_connection('udpin:127.0.0.1:14551')
print("Esperando el latido del dron...")
conexion.wait_heartbeat()
print(f"¡Conectado! (sistema {conexion.target_system})")


def esperar_ack(comando):
    """Espera la confirmación del dron para un comando concreto."""
    while True:
        ack = conexion.recv_match(type='COMMAND_ACK', blocking=True)
        if ack.command == comando:
            # result == 0 significa "aceptado"
            if ack.result == 0:
                print(f"  -> Comando {comando} aceptado")
            else:
                print(f"  -> Comando {comando} RECHAZADO (code {ack.result})")
            return ack.result

def esperar_altitud(objetivo):
    """Espera hasta que el dron alcance (casi) la altitud objetivo."""
    while True:
        msg = conexion.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
        altitud = msg.relative_alt / 1000.0
        print(f" subiendo... {altitud:.1f} m")
        if altitud >= objetivo * 0.95:  # 95% del objetivo = ya casi
            print(" Altitud alcanzada.")
            return

def esperar_llegada(lat_objetivo, lon_objetivo):
    while True:
        msg = conexion.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
        # diferencia en metros de cada eje
        dlat_m = (msg.lat - lat_objetivo) / 1e7 * 111111
        dlon_m = (msg.lon - lon_objetivo) / 1e7 * 111111
        # distancia real (hipotenusa)
        distancia = math.hypot(dlat_m, dlon_m)
        print(f"Distancia al objetivo: {distancia:.1f} m")
        if distancia < 2:
            print("Destino alcanzado")
            return

# --- 1. Cambiar a modo GUIDED ---
print("Cambiando a modo GUIDED...")
conexion.set_mode("GUIDED")
time.sleep(1)

# --- 2. Armar motores ---
print("Armando...")
conexion.mav.command_long_send(
    conexion.target_system, conexion.target_component,
    mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,  # comando: armar/desarmar
    0,        # confirmación
    1,        # param1 = 1 -> armar (0 sería desarmar)
    0, 0, 0, 0, 0, 0
)
esperar_ack(mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM)

# Esperar a que el dron confirme que está realmente armado
conexion.motors_armed_wait()
print("Motores armados.")

# --- 3. Despegar a 10 metros ---
print("Despegando a 10 m...")
conexion.mav.command_long_send(
    conexion.target_system, conexion.target_component,
    mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,  # comando: despegar
    0,
    0, 0, 0, 0, 0, 0,
    10        # param7 = altitud objetivo
)
esperar_ack(mavutil.mavlink.MAV_CMD_NAV_TAKEOFF)

print("Orden de despegue enviada. Mira el simulador.")

# Esperando a que llegue a 10 metros
print("Esperando que llegue a 10 m...")
esperar_altitud(10)

# --- 4. Leer la posición actual ---
print("Leyendo posición actual...")
pos = conexion.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
lat_actual = pos.lat    # ya viene en grados * 1e7 (entero)
lon_actual = pos.lon

# Desplazar ~50 m al norte. 1 grado de latitud ~ 111.111 m
# 50 m / 111111 m = 0.00045 grados -> * 1e7 = 4500 (en unidades de MAVLink)
lat_destino = lat_actual + 4500
lon_destino = lon_actual

# --- 5. Ir al punto (fly to) ---
print("Volando al punto (50 metros)...")
conexion.mav.set_position_target_global_int_send(
    0,
    conexion.target_system, conexion.target_component,
    mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT, # altitud relativa al suelo
    0b110111111000,  # máscara: usar solo posición
    lat_destino, lon_destino, 10, # lat, lon, altitud (10m)
    0, 0, 0,
    0, 0, 0,
    0, 0
)

# Tiempo a que llegue.
print("En camino...")
esperar_llegada(lat_destino, lon_destino)

# --- 6. Volver a casa y aterrizar ---
print("Volviendo a casa (RTL)...")
conexion.mav.command_long_send(
    conexion.target_system, conexion.target_component,
    mavutil.mavlink.MAV_CMD_NAV_RETURN_TO_LAUNCH, # comando: volver a casa y aterrizar
    0,
    0, 0, 0, 0, 0, 0, 0
)

print("Orden de RTL enviada. Mira cómo vuelve y aterriza.")