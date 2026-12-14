# Reconnaissance

Run from the Kali attacker (`192.168.50.10`) against the isolated segment.
Goal: confirm the controller is reachable and map the Modbus interface.

MITRE ATT&CK for ICS: T0846 Remote System Discovery, T0888 Remote System
Information Discovery, T0861 Point & Tag Identification, T0801 Monitor Process State.

## Host + port discovery
```bash
# who is on the segment
sudo nmap -sn 192.168.50.0/24

# is Modbus open on the Pi?
nmap -p 502 192.168.50.20

# Modbus NSE enumeration (device id, unit id)
nmap -p 502 --script modbus-discover 192.168.50.20
```

Expected: `502/tcp open  modbus` with **no authentication** required to connect.

## Interface map
The coil / register map recovered during recon is documented in
[`../../water-tank-ics/docs/modbus_register_map.md`](../../water-tank-ics/docs/modbus_register_map.md).
Summary of the attack surface (unit id 1, zero-based):

| Writable | Addr | Name | Used by |
|----------|------|------|---------|
| Coil (FC05) | 2 | MODE_MANUAL | Attack 1 |
| Coil (FC05) | 0 | INLET_CMD | Attack 1 |
| Holding (FC06) | 0 | LEVEL_MM (output) | Attack 2 (fails) |
| Holding (FC06) | 4 | HIGH_HIGH (setpoint) | Attack 3 |

The Pi→HMI Modbus traffic itself is the target of Attack 4 (MITM).
