from gpiozero import OutputDevice
from time import sleep

inlet_relay = OutputDevice(
	23,
	active_high=True,
	initial_value=False
)

outlet_relay = OutputDevice(
	24,
	active_high=True,
	initial_value=False
)

print("Dual Relay Test")
print("Stop\n")

try:
	while True:
		print("INLET relay ON")
		inlet_relay.on()
		sleep(2)

		print("INLET relay OFF")
		inlet_relay.off()
		sleep(1)

		print("OUTLET relay ON")
		outlet_relay.on()
		sleep(2)

		print("OUTLET relay OFF")
		outlet_relay.off()
		sleep(1)

except KeyboardInterrupt:
	inlet_relay.off()
	outlet_relay.off()
	print("\nBoth relays oFF - test stopped.")
