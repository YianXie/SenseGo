# SenseGo

SenseGo is a physical Go (Weiqi) board that senses every stone and its color through the board itself. The goal is to send the live position to [LucidGo](https://github.com/YianXie/LucidGo), have [LucidTree](https://github.com/YianXie/LucidTree) analyze it, and show the suggested move with LEDs under the intersections.

> **Status: stage 0, testing.** Three sensors work on a breadboard. There is no playable board yet.

## How it works

Each stone has a small magnet in its base, and each intersection has a linear Hall sensor under it. Black and white stones carry their magnets with opposite poles facing up.

With no magnet nearby, the sensor outputs about half its supply voltage. One polarity pushes the voltage up and the other pulls it down, so a single analog reading tells empty, black, and white apart.

The planned data flow is:

```text
stone placed → Pico (reads sensors) → Raspberry Pi (Go rules) → LucidTree (analysis)
                                                              → LucidGo (live view)
LEDs ← Pico ← Raspberry Pi (suggested move)
```

## Stages

Each stage has to pass its gate before the next one starts.

| Stage | Target | Scope | Gate |
| --- | --- | --- | --- |
| **0. Polarity test** (current) | Jan 2027 | A few sensors and magnets on a breadboard with a Pico | Empty, black, and white separate cleanly, even with stones off-center and neighboring points occupied |
| **1. 9×9 prototype** | Feb 2027 | 81 sensors read through multiplexers and an external ADC | 99% correct over a 100-move game |
| **2. PCB and integration** | Aug 2027 | Custom PCB, LEDs, frame, Raspberry Pi bridge, and a live mode in LucidGo | A full game syncs live with hints lit |
| **3. 19×19** (optional) | Not set | 361 sensors and a larger power design | Starts only once stage 2 is finished and documented |

## Stage 0 setup

| Part | Used |
| --- | --- |
| Microcontroller | Raspberry Pi Pico H, running MicroPython |
| Sensors | 3 × TI DRV5055 (A3 version), powered from 3.3 V |
| Sensor outputs | GP26, GP27, GP28 (the Pico's ADC pins) |
| Magnets | 5 × 2 mm N35 neodymium discs |
| Point spacing | 22 mm |

### Results so far

These are readings with a white stone centered on one sensor at a time. Each value is the mean of 50 readings over 10 seconds.

| | Sensor 1 | Sensor 2 | Sensor 3 |
| --- | --- | --- | --- |
| Empty | 1.676 V | 1.666 V | 1.670 V |
| White stone on this sensor | 1.075 V | 0.612 V | 0.565 V |
| Change | −0.601 V | −1.054 V | −1.105 V |

Neighboring sensors moved by 0.006 V or less, so a stone barely affects the next point at this spacing. Sensor 1 responds less than the other two, and the cause is not known yet.

Still to test: off-center stones and black stones on all three sensors. An earlier single-sensor check did show the opposite polarity moving the voltage the other way.

### Run the test

1. Wire each sensor to 3.3 V and GND, with its output on GP26, GP27, or GP28.
2. Open `src/main.py` in Thonny and run it on the Pico.

The script prints 50 rows of voltages, then the total and average for each sensor.

## Repository

- `src/main.py`: stage 0 sensor test
- `cad/`: 3D-print files for the stage 0 board, tray, and stone

## License

[MIT](LICENSE) © 2026 Yian Xie
