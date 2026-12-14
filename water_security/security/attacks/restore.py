#!/usr/bin/env python3
"""
Restore — return the controller to a safe baseline after testing.

  Coil 0 INLET_CMD    = 0        inlet command off
  Coil 1 OUTLET_CMD   = 0        outlet command off
  Coil 2 MODE_MANUAL  = 0        back to AUTO
  Holding 2 LOW_SETPOINT  = 44   default
  Holding 3 HIGH_SETPOINT = 94   default
  Holding 4 HIGH_HIGH     = 134  default (undo Attack 3)

NOTE: with the inline Suricata IPS active, writes to the command coils are
dropped — including this recovery write. That is the OT trade-off the project
documents: you may need to take the IPS offline to recover. Run this with the
IPS disabled.

RESPONSIBLE USE: isolated LogicLeak lab (192.168.50.0/24) only.
"""
from _mb import client, rw

DEFAULTS_COILS = {0: False, 1: False, 2: False}
DEFAULTS_REGS  = {2: 44, 3: 94, 4: 134}


def main():
    c = client()
    if not c.connect():
        print("[!] could not connect (is the IPS dropping the write?)")
        return
    for addr, val in DEFAULTS_COILS.items():
        rw(c.write_coil, addr, val)
    for addr, val in DEFAULTS_REGS.items():
        rw(c.write_register, addr, val)
    print("[+] restored: AUTO mode, commands off, setpoints 44/94/134 mm")
    c.close()


if __name__ == "__main__":
    main()
