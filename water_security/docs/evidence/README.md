# Evidence

Screenshots and captures from the security evaluation. Drop the image files
here and link them from `security/README.md`. Suggested set:

| Suggested filename | What it shows |
|--------------------|---------------|
| `attack1_hmi_seized.png`      | Mango HMI in MANUAL / inlet ON during command injection |
| `attack1_tank_fill.png`       | Tank filling to the HIGH_HIGH interlock (physical consequence) |
| `attack1_wazuh_alert.png`     | Wazuh level-12 alert (rule 100101/100102) |
| `attack1_suricata_srcip.png`  | Suricata flagging the coil write with source IP 192.168.50.10 |
| `attack1_ips_drop.png`        | Inline IPS dropping the write (client retries fail) |
| `attack3_highhigh_250.png`    | HIGH_HIGH read back as 250 mm (setpoint tamper persists) |
| `attack4_hmi_spoof.png`       | HMI showing 70 mm vs a direct Pi read of ~73 mm |
| `attack4_arpwatch.png`        | arpwatch "changed ethernet address" alert |

Tip: a few well-captioned screenshots beat a large dump.
