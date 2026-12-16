# Drone control with pymavlink + ArduPilot SITL

Learning scripts to control a drone through code using the **MAVLink**
protocol, tested against the **ArduPilot SITL** simulator (no hardware).
Project focused on drone autonomy and security.

## Scripts

| File | What it does |
| --- | --- |
| `latido.py` | Connects to the drone and waits for the first *heartbeat*. |
| `panel.py` | Real-time telemetry panel (mode, altitude, battery). |
| `despegar.py` | Guided mission: arms, takes off, flies to a point and returns (RTL). |
| `mision.py` | The same mission refactored into reusable functions. |

## Concepts applied

- MAVLink communication: heartbeat, telemetry and command sending.
- Waiting for acknowledgement (`COMMAND_ACK`) before each step.
- Waiting on real conditions (actual altitude and distance) instead of fixed delays.
- Bitmasks (`type_mask`) for `SET_POSITION_TARGET`.

## Usage

Requires ArduPilot SITL running and forwarding telemetry to port 14551:

​```
output add 127.0.0.1:14551
​```

Install dependencies and run:

​```
pip install pymavlink
python3 mision.py
​```

## Author

Marco Fernández — [github.com/marfern3](https://github.com/marfern3)
