# LogicLeak — Water-Tank Industrial Control System

[![Demo video](https://img.shields.io/badge/▶%20Demo-YouTube-red)](https://youtu.be/J6NLlCS9maI)

A small-scale, networked ICS security testbed. Senior project, Computer Engineering, Cal Poly Pomona (EGR 4830).

## Overview
This project recreates the behavior of a real industrial process-control environment at a benchtop scale. A Raspberry Pi 4 reads the water level in a tank and drives two DC pumps to keep that level within a target range, moving water between a reservoir and the main tank. On top of this physical process sits a SCADA stack (Modbus TCP + Mango Automation + an HMI dashboard).

### The project has two parts:
1. **Control / ICS side** — a functioning water-management process: the level is sensed continuously and the inlet/outlet pumps are controlled automatically by the Pi or remotely through the SCADA system.
2. **Cybersecurity side** — the completed ICS is placed on an isolated network and evaluated for vulnerabilities, with real attacks launched from an attacker workstation to demonstrate their physical impact on the process, then hardened with host and network monitoring to measure the before-and-after difference.

## System Architecture
The system is organized into three layers.

### 1) Physical Layer
• Raspberry Pi 4 — primary controller; reads the level sensor and drives the relays.  
• HC-SR04 ultrasonic sensor — measures the water level in the tank (usable span ≈ 264 mm).  
• Relay modules (2×) — switch the two pumps on/off under GPIO control.  
• 5V DC pumps (2×) — pump 1 fills the tank from the reservoir; pump 2 recirculates/drains back to the reservoir.  
• Water tank and reservoir.

### 2) Control Layer
• Python control loop on the Pi — AUTO hysteresis (fill below the low setpoint, stop at the high setpoint), a high-high overflow cutoff and a dry-run guard that run in **both** modes, plus a MANUAL override.  
• Modbus TCP server (port 502, unit ID 1) — exposes the live plant state and command/setpoint registers. See [`water-tank-ics/docs/modbus_register_map.md`](water-tank-ics/docs/modbus_register_map.md).  
• [Mango Automation](https://radixiot.com/) 5.6.4 (Docker) — SCADA/HMI polling the Pi, with a "Water Tank HMI" dashboard.

A hardware safety layer independent of the Pi (a float switch at a hard high mark, dry-run protection and a manual power cutoff) backstops every test, mirroring how real plants separate control from a dedicated safety system.

### 3) Security Layer
The finished ICS is placed on an **isolated, air-gapped segment** (`192.168.50.0/24`, one unmanaged switch, no DHCP or gateway) and evaluated with a before-and-after method.

| Role | Host | IP |
|------|------|----|
| Controller | Raspberry Pi 4 (Modbus server; later Wazuh agent + Suricata) | `192.168.50.20` |
| HMI / SCADA | Mango Automation | `192.168.50.30` |
| Attacker | Kali Linux (pymodbus, nmap, arpspoof, scapy) | `192.168.50.10` |
| SIEM / defense | Wazuh manager + indexer + dashboard | `192.168.50.40` |

**Why it's exposed:** Modbus/TCP has no authentication, integrity, or encryption — any well-formed request that reaches the controller is treated as legitimate.

#### Attacks (run against the unsecured baseline, then re-run against the hardened system)
1. **Command injection** — a credential-free client writes `MODE_MANUAL` then `INLET_CMD` to seize the pumps. *Succeeds.* The tank fills until the independent HIGH_HIGH interlock cuts the inlet. `T0855 / T0858 / T0831`.
2. **False sensor-data injection** — writing the measured `LEVEL_MM` register. *Fails by design* — the controller re-asserts the true value every 0.5 s cycle, so the spoof never holds. `T0856 / T0832`.
3. **Parameter tampering** — writing the `HIGH_HIGH` setpoint. *Succeeds* and persists, because setpoints are controller inputs rather than re-asserted outputs — defeating the overflow guard. `T0836`.
4. **MITM view spoof** — ARP-spoof between the Pi and HMI and rewrite Modbus responses in transit so the HMI shows a false level while the real level differs. *Succeeds.* `T0830 / T0832 / T0856`.

> **Key lesson:** a write holds only when its target is an input the controller reads (commands, setpoints), not an output it continuously re-asserts (the measured level). The write-exploitable surface is commands and setpoints, not sensor readings.

#### Defense stack
- **Wazuh** — host IDS reading the controller's own audit log (command-injection writes → level-12 alerts).
- **Suricata** — network IDS on the Pi's interface (flags the Modbus coil writes on the wire, with the attacker's source IP); also run **inline via NFQUEUE** as an IPS to drop the malicious write.
- **arpwatch** — ARP-layer sensor that catches the MITM (`changed ethernet address`), which the Modbus-content rules are blind to.

#### Before / after results
| Attack | Unsecured baseline | Hardened system |
|--------|--------------------|-----------------|
| Command injection | Succeeds, silent (0 alerts) | **Detected** (Wazuh + Suricata, with source IP) **and prevented** inline (IPS) |
| False sensor data | Fails (overwritten < 0.1 s) | Still fails |
| Parameter tampering | Succeeds (setpoint write persists) | Still gets through — appears in the audit log; no inline block built |
| MITM view spoof | Succeeds (HMI 70 mm vs true ~73 mm) | Still gets through — **detected** live by arpwatch; mitigate with static ARP / segmentation / TLS |

Two findings stand out: inline prevention at the controller also blocked the legitimate recovery script (availability and safety outrank integrity in OT — which is why NIST SP 800-82 puts strong prevention at the IT/OT boundary and detection on the plant floor); and a defense stack has blind spots between layers (the Modbus monitoring that caught injection was blind to the MITM).

## Repository layout
```
.
├── README.md                     # this file
├── Testing Components/           # standalone bring-up scripts (relay, sensor, controller)
└── water-tank-ics/               # the controller application
    ├── README.md                 # full control-side setup, calibration, run steps
    ├── config.yaml               # pins, calibration, setpoints (single source of truth)
    ├── src/                      # sensor, pumps, state, Modbus server, controller, main
    ├── tools/                    # sensor / pump / Modbus bring-up checks
    ├── tests/                    # off-Pi test suite (stubbed GPIO + pymodbus)
    ├── docs/modbus_register_map.md
    └── systemd/watertank.service
```

## Quick start
See [`water-tank-ics/README.md`](water-tank-ics/README.md) for full setup, calibration, and run steps. On the Pi:
```bash
cd water-tank-ics
pip install -r requirements.txt --break-system-packages
python3 -m tools.check_sensor        # live level
python3 -m tools.check_pumps         # cycle each relay
sudo python3 -m src.main             # start controller (port 502 needs root)
```

## Demo
▶ **Water tank demo:** https://youtu.be/J6NLlCS9maI

## Credits
- **Author:** Yen Nguyen
- **Advisor:** Prof. Valerio Formicola
- **Institution:** California State Polytechnic University, Pomona — Electrical & Computer Engineering (EGR 4830, Senior Project)

Built for education and research on an isolated testbed. The attacks here are deliberately disruptive and are intended to run **only** on the air-gapped lab network described above — never against equipment you do not own.

## References
Modbus/TCP Security (TLS); MITRE ATT&CK for ICS; NIST SP 800-82 Rev. 3; the Oldsmar (2021) and CISA IRGC/PLC (2023) water-sector incidents; and Stuxnet as the classic falsified-process-view case. Full citations are in the project's executive summary.
