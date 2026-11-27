from gpiozero import DistanceSensor
from time import sleep

sensor = DistanceSensor(
	echo=17,
	trigger=4,
	max_distance=2,
)

print("HC-SR04 Water Tank Sensor Test")
print("Press Ctrl+C to stop.\n")

try:
	while True:
		distance_cm = sensor.distance * 100
		print(f"Distance: {distance_cm:.1f} cm")
		sleep(1)

except KeyboardInterrupt:
	print("\nSensor test stopped.")

