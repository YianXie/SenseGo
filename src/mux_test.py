"""Stage 1, step 4: read the stage 0 sensors through one CD74HC4067.

Wiring:
    VCC -> Pico 3V3       GND and EN -> ground
    S0  -> GP10           S1 -> GP11
    S2  -> GP12           S3 -> GP13
    SIG -> GP26           sensor outputs -> C0, C1, C2

Unplug the old sensor wires from GP26, GP27 and GP28 first.
"""

from machine import ADC, Pin
import time


# The multiplexer channels to read.
# C0, C1, C2 only use S0 and S1. To test S2 and S3 as well, move the three
# sensor outputs to C4, C8 and C15, and change this to [4, 8, 15].
CHANNELS = [0, 1, 2]

STONE_ON = 0.10  # volts away from empty, same as main.py
SETTLE_US = 50  # wait after switching channels, in microseconds
ROW_DELAY = 0.2  # seconds between rows

# Same startup check as main.py.
EMPTY_VOLTS = 1.65
EMPTY_RANGE = 0.25

select = [Pin(n, Pin.OUT, value=0) for n in (10, 11, 12, 13)]  # S0 to S3
sig = ADC(26)


def read_channel(channel, n=50):
    """Switch to one channel and return its average voltage."""
    for bit, pin in enumerate(select):
        pin.value((channel >> bit) & 1)
    time.sleep_us(SETTLE_US)
    sig.read_u16()  # throw away the first reading after switching
    return sum(sig.read_u16() for _ in range(n)) / n * 3.3 / 65535


def label(change):
    if change > STONE_ON:
        return "black"
    if change < -STONE_ON:
        return "white"
    return "empty"


def problems(empty):
    """Return the positions whose empty voltage looks wrong."""
    return [i for i, v in enumerate(empty) if abs(v - EMPTY_VOLTS) > EMPTY_RANGE]


def calibrate(rows=10):
    """Return the average empty voltage of each channel."""
    total = [0] * len(CHANNELS)
    for _ in range(rows):
        for index, channel in enumerate(CHANNELS):
            total[index] += read_channel(channel)
        time.sleep(ROW_DELAY)
    return [t / rows for t in total]


def run():
    print("Calibrating: keep all magnets away...")
    empty = calibrate()
    for channel, volt in zip(CHANNELS, empty):
        print(f"C{channel}: empty = {volt:.3f} V")
    for index in problems(empty):
        print(f"C{CHANNELS[index]} doesn't look empty: check its wires.")

    # Keep going even after a warning, so you can watch the voltages
    # while you push the wires in. Then run it again to recalibrate.
    while True:
        row = []
        for channel, base in zip(CHANNELS, empty):
            volt = read_channel(channel)
            change = volt - base
            row.append(f"C{channel}: {volt:.3f} V ({change:+.3f}) {label(change)}")
        print(" | ".join(row))
        time.sleep(ROW_DELAY)


if __name__ == "__main__":
    run()
