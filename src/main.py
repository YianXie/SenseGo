from machine import ADC
import time


sensors = [ADC(26), ADC(27), ADC(28)]


def volts(s, n=50):
    return sum(s.read_u16() for _ in range(n)) / n * 3.3 / 65535


cnt = 0
total = [0, 0, 0]

while cnt < 50:
    for index, sensor in enumerate(sensors):
        volt = round(volts(sensor), 3)
        total[index] += volt
        print(f"{volt} V", end=" ")
    print()
    cnt += 1
    time.sleep(0.2)
    
for index, reading in enumerate(total):
    print(f"{index}: {reading} \t {reading / 50}")

