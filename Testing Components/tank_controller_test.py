from gpiozero import OutputDevice, DistanceSensor

TRIG = 4
ECHO = 17

INLET_RELAY = 23
OUTLET_RELAY = 24

sensor = DistanceSensor(
	echo=ECHO,
	trigger=TRIG,
	max_distance=2
)

inlet = OutputDevice(
	INLET_RELAY,
	active_high=True,
	initial_value=False
)

outlet = OutputDevice(
	OUTLET_RELAY,
	active_high=True,
	initial_value=False
)

print("\n=== WATER TANK CONTROLLER ===")
print("1 = INLET ON")
print("2 = INLET OFF")
print("3 = OUTLET ON")
print("4 = OUTLET OFF")
print("s = SENSOR READING")
print("q = QUIT")

try:
	while True:
		command = input("\nCommand: ").lower()

		if command == "1":
			inlet.on()
			print("INLET RELAY: ON")

		elif command == "2":
			inlet.off()
			print("INLET RELAY: OFF")

		elif command == "3":
			outlet.on()
			print("OUTLET RELAY: ON")

		elif command == "4":
			outlet.off()
			print("OUTLET RELAY: OFF")
		elif command == "s":
			distance_cm = sensor.distance * 100
			print(f"Distance: {distance_cm:.1f} cm")
		elif command == "q":
			break
		else:
			print("Invalid command.")

finally:
	inlet.off()
	outlet.off()
	print("\nRelays OFF")
	print("Controller stopped")
