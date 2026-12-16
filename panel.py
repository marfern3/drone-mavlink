from pymavlink import mavutil

conexion = mavutil.mavlink_connection('udpin:127.0.0.1:14551')
print("Esperando el latido del dron...")
conexion.wait_heartbeat()
print("¡Conectado!")

# Variables donde guardamos el último dato de cada tipo.
altitud = 0.0
bateria = 0
modo = "?"

while True:
	mensaje = conexion.recv_match(blocking=True)
	tipo = mensaje.get_type()

	if tipo == 'GLOBAL_POSITION_INT':
		altitud = mensaje.relative_alt / 1000.0
	elif tipo == 'SYS_STATUS':
		bateria = mensaje.battery_remaining	# en %
	elif tipo == 'HEARTBEAT':
		modo = mavutil.mode_string_v10(mensaje) #traduce el número a texto

	# panel: \r vuelve al inicio de la línea y la reescribe
	print(f"\r Modo: {modo:10} | Altitud: {altitud:6.2f} m | Batería: {bateria:3}%", end="")
