from gpiozero import OutputDevice
from time import sleep

relay = OutputDevice(23, active_high=True, initial_value=False)

print("Relay 1 Test - GPIO23")

try:
	while True:
		print("Relay ON")
		relay.on()
		sleep(2)

		print("Relay OFF")
		relay.off()
		sleep(2)

except KeyboardInterrupt:
	relay.off()
	print("\nRelay test stopped.")
