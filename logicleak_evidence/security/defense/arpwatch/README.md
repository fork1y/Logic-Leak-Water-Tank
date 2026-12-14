# arpwatch — ARP-layer detection for the MITM (Attack 4)

The MITM makes **no** write to the controller, so the Wazuh and Suricata
Modbus rules are blind to it. It has to be caught one layer down, at ARP.
arpwatch runs on the Pi, learns the real MAC addresses on the segment, and
logs the moment the HMI's address flips to the attacker's MAC.

## Setup (on the Pi)
```bash
sudo apt install arpwatch

# arpwatch EXITS at startup unless its data file already exists — create it:
sudo touch /var/lib/arpwatch/arp.dat

# run on the wired lab interface
sudo arpwatch -i eth0 -u root -f /var/lib/arpwatch/arp.dat
```

## Let it learn first
Leave it running on the quiet network for a minute so it records the real
MACs (`new station` lines for `.20` and `.30`) **before** you start the
attack — otherwise it has no baseline to compare against.

## Watch the alerts
arpwatch logs by syslog **tag**, not a systemd unit:
```bash
journalctl -t arpwatch -f
```

During the MITM you should see:
```
changed ethernet address 192.168.50.30  00:0c:29:25:0c:49 (00:e0:6c:0a:2e:57)
```
i.e. the HMI's IP (.30) now resolves to Kali's MAC. Cross-check with:
```bash
ip neigh        # .30 (HMI) and .10 (Kali) share one MAC = ARP spoofing
```

## Prevention (architectural — there is no inline block for a MITM)
Static ARP entries on the Pi and HMI, switch port security, or Modbus/TCP
Security (TLS) remove the on-path position entirely.

## Open item
Feed the arpwatch alert into the Wazuh dashboard (journald -> agent) so the
ARP detection shows up alongside the Attack 1 alerts in one place.
