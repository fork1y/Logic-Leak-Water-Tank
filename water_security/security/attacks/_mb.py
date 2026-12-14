"""
Shared Modbus helper for the LogicLeak attack scripts.

pymodbus changed the keyword for the unit/slave id across versions
(slave= / unit= / device_id=). rw() tries each so the same script runs
on whatever version is installed on the Kali box.

RESPONSIBLE USE: these scripts target the LogicLeak controller on the
isolated, air-gapped lab segment (192.168.50.0/24) only. Do not run them
against any system you do not own and control.
"""

PI_HOST = "192.168.50.20"   # Raspberry Pi controller
PI_PORT = 502               # Modbus/TCP
UNIT    = 1                 # unit / slave id


def rw(fn, *args, unit=UNIT):
    """Call a pymodbus client method, adapting to the version's unit kwarg."""
    for kw in ("slave", "unit", "device_id"):
        try:
            return fn(*args, **{kw: unit})
        except TypeError:
            continue
    return fn(*args)  # last resort: positional / default unit


def client():
    from pymodbus.client import ModbusTcpClient
    return ModbusTcpClient(PI_HOST, port=PI_PORT)
