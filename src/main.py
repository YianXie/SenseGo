from machine import ADC
import time


# True: print 50 rows of voltages plus averages, for the test spreadsheet.
# False: detect stones until you press Stop.
MEASURE_ONLY = False

# Volts away from the empty reading. Chosen from the stage 0 tests, where the
# weakest of 20 normal placements was 0.24 V and noise stayed under about 0.02 V.
STONE_ON = 0.10  # a stone is there above this
STONE_OFF = 0.05  # the stone is gone below this

STEADY_READINGS = 3  # matching readings in a row before a change counts
DRIFT_RATE = 0.01  # how fast an empty point follows drift (0 = never)
ROW_DELAY = 0.2  # seconds between rows

# An empty sensor reads about half of 3.3 V. Further away than
# EMPTY_RANGE at startup means a stone is probably on it.
EMPTY_VOLTS = 1.65
EMPTY_RANGE = 0.25

sensors = [ADC(26), ADC(27), ADC(28)]


def volts(s, n=50):
    return sum(s.read_u16() for _ in range(n)) / n * 3.3 / 65535


def measure():
    cnt = 0
    total = [0, 0, 0]

    while cnt < 50:
        for index, sensor in enumerate(sensors):
            volt = round(volts(sensor), 3)
            total[index] += volt
            print(f"{volt} V", end=" ")
        print()
        cnt += 1
        time.sleep(ROW_DELAY)

    for index, reading in enumerate(total):
        print(f"{index}: {reading} \t {reading / 50}")


def calibrate(rows=10):
    """Return the average empty voltage of each sensor."""
    total = [0] * len(sensors)
    for _ in range(rows):
        for index, sensor in enumerate(sensors):
            total[index] += volts(sensor)
        time.sleep(ROW_DELAY)
    return [t / rows for t in total]


def classify(change, state):
    """Turn a voltage change into a state, given the current state."""
    if change > STONE_ON:
        return "black"
    if change < -STONE_ON:
        return "white"
    # Between the two thresholds, keep a stone that is already there.
    if state == "black" and change > STONE_OFF:
        return "black"
    if state == "white" and change < -STONE_OFF:
        return "white"
    return "empty"


class Point:
    """One intersection: its empty voltage and what is on it now."""

    def __init__(self, empty):
        self.empty = empty
        self.state = "empty"
        self.candidate = "empty"  # a new state waiting to be confirmed
        self.count = 0

    def update(self, volt):
        """Use one new reading. Return the change from empty, in volts."""
        change = volt - self.empty
        new = classify(change, self.state)

        if new == self.state:
            self.count = 0
        elif new == self.candidate:
            self.count += 1
        else:
            self.candidate = new
            self.count = 1

        if self.count >= STEADY_READINGS:
            self.state = new
            self.count = 0

        # Follow slow drift, but only while nothing is near the sensor.
        if self.state == "empty" and abs(change) < STONE_OFF:
            self.empty += DRIFT_RATE * change

        return change


def detect():
    print("Calibrating: keep the board empty...")
    empty = calibrate()

    for index, volt in enumerate(empty):
        print(f"Sensor {index + 1}: empty = {volt:.3f} V")
    for index, volt in enumerate(empty):
        if abs(volt - EMPTY_VOLTS) > EMPTY_RANGE:
            print(f"Sensor {index + 1} doesn't look empty.")
            print("Clear the board, check its wires, and run again.")
            return

    points = [Point(volt) for volt in empty]
    while True:
        row = []
        for sensor, point in zip(sensors, points):
            volt = volts(sensor)
            change = point.update(volt)
            row.append(f"{volt:.3f} V ({change:+.3f}) {point.state}")
        print(" | ".join(row))
        time.sleep(ROW_DELAY)


if __name__ == "__main__":
    if MEASURE_ONLY:
        measure()
    else:
        detect()
