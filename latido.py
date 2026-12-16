from pymavlink import mavutil

# 1. Conectar al dron por el puerto UDP donde MAVProxy reenvía la telemetría.
conexion = mavutil.mavlink_connection('udpin:127.0.0.1:14551')

# 2. Esperar al primer heartbeat (latido)
print("Esperando el latido del dron...")
conexion.wait_heartbeat()

# 3. Si llegamos aquí, hay un dron al otro lado.
print("¡Latido recibido!")
print(f" Sistema: {conexion.target_system}")
print(f" Componente: {conexion.target_component}")

# 4. Ahora escuchamos la altitud en bucle.
print("\n Escuchando altitud (Ctrl + C para parar)...")
while True:
	mensaje = conexion.recv_match(type='GLOBAL_POSITION_INT', blocking=True)
	altitud_relativa = mensaje.relative_alt / 1000.0 # viene en milímetros
	rumbo_relativo = mensaje.hdg / 100.0
	print(f" Altitud sobre el suelo: {altitud_relativa:.2f} m and Rumbo: {rumbo_relativo:.2f} º")
