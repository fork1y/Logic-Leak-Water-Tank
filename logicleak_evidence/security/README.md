# LogicLeak — Security Evaluation

Phase 2 of the project: the finished water-tank ICS is placed on an isolated,
air-gapped network and evaluated with a **before-and-after** method — run each
attack against the unsecured baseline, then re-run it against a hardened system
and measure the difference.

> ⚠️ **Responsible use.** Everything here is for the isolated LogicLeak lab
> (`192.168.50.0/24`) only. The attacks are deliberately disruptive. Never run
> them against equipment you do not own and control.

## Lab segment
One unmanaged switch, static addressing, no DHCP or gateway.

| Role | Host | IP |
|------|------|----|
| Controller | Raspberry Pi 4 (Modbus server; later Wazuh agent + Suricata) | `192.168.50.20` |
| HMI / SCADA | Mango Automation 5.6.4 | `192.168.50.30` |
| Attacker | Kali Linux | `192.168.50.10` |
| SIEM / defense | Wazuh manager + indexer + dashboard | `192.168.50.40` |

**Why it's exposed:** Modbus/TCP has no authentication, integrity, or
encryption — any well-formed request that reaches the controller is accepted.

## Layout
```
security/
├── recon/recon.md                        nmap + interface map
├── attacks/
│   ├── _mb.py                             shared Modbus helper (version-agnostic)
│   ├── attack1_command_injection.py      seize MANUAL + drive the pump   (SUCCEEDS)
│   ├── attack2_false_sensor.py           spoof LEVEL_MM register         (FAILS by design)
│   ├── attack3_param_tamper.py           raise HIGH_HIGH setpoint        (SUCCEEDS)
│   ├── attack4_mitm_level_spoof.py       rewrite responses in transit    (SUCCEEDS)
│   └── restore.py                        return controller to AUTO/defaults
├── defense/
│   ├── wazuh/      local_rules.xml + agent ossec.conf snippet
│   ├── suricata/   modbus.rules (passive + inline IPS notes)
│   └── arpwatch/   ARP-layer detection for the MITM
└── requirements.txt                      pymodbus, scapy, netfilterqueue
```

## Run (from Kali)
```bash
pip install -r requirements.txt --break-system-packages
cd attacks
python3 attack1_command_injection.py     # watch the tank fill to the interlock
python3 restore.py                        # always restore afterwards
python3 attack2_false_sensor.py           # shows the spoof being overwritten
python3 attack3_param_tamper.py ; python3 restore.py
# attack4 needs arpspoof + iptables first — see the header of the script
```

## The four attacks

| # | Attack | Baseline | Hardened | MITRE |
|---|--------|----------|----------|-------|
| 1 | Command injection | Succeeds, silent (0 alerts) | **Detected** (Wazuh + Suricata w/ source IP) **and prevented** inline (IPS) | T0855 / T0858 / T0831 |
| 2 | False sensor data | Fails — overwritten < 0.1 s | Still fails | T0856 / T0832 |
| 3 | Parameter tampering | Succeeds — setpoint write persists | Still gets through — appears in audit log; no inline block built | T0836 |
| 4 | MITM view spoof | Succeeds — HMI 70 mm vs true ~73 mm | Still gets through — **detected** by arpwatch | T0830 / T0832 / T0856 |

## Two findings an evaluator should see
1. **A write holds only if the target is a controller input.** Commands and
   setpoints (inputs) are attackable and persist; the measured level (an
   output) is re-asserted every 0.5 s cycle and cannot be spoofed by a direct
   write — which is why Attack 2 fails and Attack 4 (in transit) is needed.
2. **Inline prevention in OT is double-edged.** The IPS that blocked the
   injection also blocked the legitimate recovery write — availability and
   safety outrank integrity, so real plants put prevention at the IT/OT
   boundary and run detection, with a human in the loop, on the plant floor.

## Defense stack
- **Wazuh** — host IDS on the controller's audit log → `security/defense/wazuh/`
- **Suricata** — network IDS on the Pi's interface, passive + inline IPS → `security/defense/suricata/`
- **arpwatch** — ARP-layer sensor that catches the MITM → `security/defense/arpwatch/`

Evidence screenshots are in [`../docs/evidence/`](../docs/evidence/).
