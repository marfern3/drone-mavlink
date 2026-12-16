import time
import math
from pymavlink import mavutil


def conectar():
    """Conecta al dron y espera el primer latido. Devuelve la conexión."""
    conexion = mavutil.mavlink_connection('udpin:127.0.0.1:14551')
    print("Esperando el latido del dron...")
    conexion.wait_heartbeat()
    print(f"¡Conectado! (sistema {conexion.target_system})")
    return conexion


def esperar_ack(conexion, comando):
    """Espera la confirmación de un comando."""
    while True:
        ack = conexion.recv_match(type='COMMAND_ACK', blocking=True)
        if ack.command == comando:
            if ack.result == 0:
                print(f"  -> Comando {comando} aceptado")
            else:
                print(f"  -> Comando {comando} RECHAZADO (code {ack.result})")
            return ack.result


def esperar_altitud(conexion, objetivo):
    """Espera hasta alcanzar (casi) la altitud objetivo."""
    while True:
        msg = conexion.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
        altitud = msg.relative_alt / 1000.0
        print(f" subiendo... {altitud:.1f} m")
        if altitud >= objetivo * 0.95:  # 95% del objetivo = ya casi
            print(" Altitud alcanzada.")
            return

def esperar_llegada(conexion, lat_objetivo, lon_objetivo):
    """Espera hasta estar a menos de 2 m del destino."""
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

def armar_y_despegar(conexion, altitud):
    """Cambia a GUIDED, arma y despega a la altitud dada."""
    print("Cambiando a modo GUIDED...")
    conexion.set_mode("GUIDED")
    time.sleep(1)

    print("Armando...")
    conexion.mav.command_long_send(
        conexion.target_system, conexion.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        1,                    # param1 = 1 -> armar
        0, 0, 0, 0, 0, 0
    )
    esperar_ack(conexion, mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM)
    conexion.motors_armed_wait()
    print("Motores armados.")

    print(f"Despegando a {altitud} m...")
    conexion.mav.command_long_send(
        conexion.target_system, conexion.target_component,
        mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
        0,
        0, 0, 0, 0, 0, 0,
        altitud               # usa el argumento, no un 10 fijo
    )
    esperar_ack(conexion, mavutil.mavlink.MAV_CMD_NAV_TAKEOFF)
    esperar_altitud(conexion, altitud)

def ir_a_punto(conexion, lat, lon, altitud):
    """Manda el dron a una coordenada y espera a que llegue."""
    print("Volando al punto...")
    conexion.mav.set_position_target_global_int_send(
        0,
        conexion.target_system, conexion.target_component,
        mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
        0b110111111000,       # máscara: usar solo posición
        lat, lon, altitud,    # <- los argumentos de la función
        0, 0, 0,
        0, 0, 0,
        0, 0
    )
    esperar_llegada(conexion, lat, lon)

def volver_a_casa(conexion):
    """Vuelve al punto de despegue y aterriza (RTL)."""
    conexion.mav.command_long_send(
        conexion.target_system, conexion.target_component,
        mavutil.mavlink.MAV_CMD_NAV_RETURN_TO_LAUNCH, # comando: volver a casa y aterrizar
        0,
        0, 0, 0, 0, 0, 0, 0
)

# --- Programa principal ---
def main():
    conexion = conectar()
    armar_y_despegar(conexion, 10)

    # Leer posición actual y calcular destino 50 m al norte
    pos = conexion.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
    lat_destino = pos.lat + 4500
    lon_destino = pos.lon

    ir_a_punto(conexion, lat_destino, lon_destino, 10)
    volver_a_casa(conexion)
    print("Misión completa.")


if __name__ == "__main__":
    main()