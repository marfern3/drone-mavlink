# Control de drones con pymavlink + ArduPilot SITL

Scripts de aprendizaje para controlar un dron por código mediante el
protocolo **MAVLink**, probados contra el simulador **ArduPilot SITL**
(sin hardware). Proyecto orientado a autonomía y seguridad de drones.

## Scripts

| Archivo | Qué hace |
| --- | --- |
| `latido.py` | Conecta al dron y espera el primer *heartbeat*. |
| `panel.py` | Panel de telemetría en tiempo real (modo, altitud, batería). |
| `despegar.py` | Misión guiada: arma, despega, va a un punto y vuelve (RTL). |
| `mision.py` | La misma misión refactorizada en funciones reutilizables. |

## Conceptos aplicados

- Comunicación MAVLink: heartbeat, telemetría y envío de comandos.
- Espera de confirmación (`COMMAND_ACK`) antes de cada paso.
- Espera por condición (altitud y distancia reales) en vez de tiempos fijos.
- Máscaras de bits (`type_mask`) para `SET_POSITION_TARGET`.

## Uso

Requiere ArduPilot SITL corriendo y reenviando telemetría al puerto 14551:

​```
output add 127.0.0.1:14551
​```

Instalar dependencias y ejecutar:

​```
pip install pymavlink
python3 mision.py
​```

## Autor

Marco Fernández — [github.com/marfern3](https://github.com/marfern3)
