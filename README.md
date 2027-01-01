# SenseGo

SenseGo is a physical Go (Weiqi) board that senses every stone and its color through the board itself. The goal is to send the live position to [LucidGo](https://github.com/YianXie/LucidGo), have [LucidTree](https://github.com/YianXie/LucidTree) analyze it, and show the suggested move with LEDs under the intersections.

> **Status: stage 0 tests passed.** Three sensors detect black, white, and empty on a breadboard. Stage 1 is next. There is no playable board yet.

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

| Stage                          | Target   | Scope                                                                    | Gate                                                                                                  |
| ------------------------------ | -------- | ------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| **0. Polarity test** (passed)  | Jan 2027 | A few sensors and magnets on a breadboard with a Pico                    | Empty, black, and white separate cleanly, even with stones off-center and neighboring points occupied |
| **1. 9×9 prototype**           | Feb 2027 | 81 sensors read through multiplexers and an external ADC                 | 99% correct over a 100-move game                                                                      |
| **2. PCB and integration**     | Aug 2027 | Custom PCB, LEDs, frame, Raspberry Pi bridge, and a live mode in LucidGo | A full game syncs live with hints lit                                                                 |
| **3. 19×19** (optional)        | Not set  | 361 sensors and a larger power design                                    | Starts only once stage 2 is finished and documented                                                   |

## Related project: Saiboard

SenseGo is not the first board of this kind. [Saiboard](https://github.com/miliar/saiboard) by [miliar](https://github.com/miliar) is an open-source 19×19 Go board built on the same idea: a magnet in each stone, a Hall sensor under each point, and LEDs that show AI suggestions. It also has a touch plate that detects when a move is finished, and a web app for playing and reviewing games.

SenseGo is a separate, smaller project. It starts at 9×9, is designed to work with LucidGo and LucidTree, and publishes its detection test results below. It does not use Saiboard's code or design files, which are licensed under GPL-3.0.

SenseGo has only finished stage 0, so the last column is not built yet:

|             | Saiboard                                                       | SenseGo today                        | SenseGo plan                                                   |
| ----------- | -------------------------------------------------------------- | ------------------------------------ | -------------------------------------------------------------- |
| Board       | 19×19, CNC-cut wood                                            | No board yet, only a breadboard test | 9×9 prototype (stage 1)                                        |
| Sensors     | 361 AH49E Hall sensors                                         | 3 DRV5055 Hall sensors               | 81 DRV5055 Hall sensors (stage 1)                              |
| Stones      | Resin, with a 7×4 mm N35 magnet inside a zinc-plated steel nut | 5×2 mm N35 magnet in the base        | Same magnets                                                   |
| Electronics | ESP32-S3 and several custom PCBs                               | Raspberry Pi Pico H on a breadboard  | Multiplexers and an ADC (stage 1), then a custom PCB (stage 2) |
| AI hints    | KataGo on a Raspberry Pi 4, shown with LEDs                    | None                                 | LucidTree, shown with LEDs (stage 2)                           |
| App         | Flutter web app                                                | Not connected to LucidGo yet         | Live mode in LucidGo (stage 2)                                 |

## Stage 0 setup

| Part            | Used                                            |
| --------------- | ----------------------------------------------- |
| Microcontroller | Raspberry Pi Pico H, running MicroPython        |
| Sensors         | 3 × TI DRV5055 (A3 version), powered from 3.3 V |
| Sensor outputs  | GP26, GP27, GP28 (the Pico's ADC pins)          |
| Magnets         | 5 × 2 mm N35 neodymium discs                    |
| Point spacing   | 22 mm                                           |

### Results so far

Each voltage is the mean of 50 readings over 10 seconds, and each change is measured from that sensor's empty reading.

The recorded measurements, including every individual normal-placement reading, are in the [stage 0 testing results spreadsheet](https://docs.google.com/spreadsheets/d/16ApeBxbBtgtdV9sXwP4dh_KkZwrkBLQKohahvKoXRx8/edit?usp=sharing). The occupied-neighbors check is recorded only in this README.

**Centered stones**, one at a time:

|             | Sensor 1           | Sensor 2           | Sensor 3           |
| ----------- | ------------------ | ------------------ | ------------------ |
| Empty       | 1.698 V            | 1.689 V            | 1.692 V            |
| Black stone | 2.751 V (+1.053 V) | 2.942 V (+1.253 V) | 2.728 V (+1.036 V) |
| White stone | 0.717 V (−0.981 V) | 0.545 V (−1.144 V) | 0.687 V (−1.005 V) |

Black and white move the voltage in opposite directions. In every single-stone test, the sensors without a stone moved by 0.008 V or less, so a stone barely affects the next point at this spacing.

**Normal placement:** each color was placed on sensor 2 by eye 10 times, as in a real game. The target was a change of at least 0.15 V.

|       | Passed | Smallest change | Largest change |
| ----- | ------ | --------------- | -------------- |
| Black | 10/10  | +0.236 V        | +1.197 V       |
| White | 10/10  | −0.611 V        | −1.108 V       |

**Off-center stones** on sensor 2. The distances are approximate because they were set by eye with a ruler. The white stone probably moved less than listed, so black is the safer guide.

| Distance (approx.) | Black    | White    |
| ------------------ | -------- | -------- |
| 1 mm               | +0.756 V | −1.051 V |
| 2 mm               | +0.441 V | −0.884 V |
| 3 mm               | +0.196 V | −0.714 V |
| 4 mm               | +0.057 V | −0.409 V |
| 5 mm               | −0.025 V | −0.185 V |

Based on these results, `src/main.py` counts a stone as placed above 0.10 V of change and removed below 0.05 V. A black stone about 4 mm off center would still be missed.

**Occupied neighbors**, with `src/main.py` running on the Pico. A black stone stayed on point 1 and a white stone on point 3 while point 2 changed:

| Point 2       | Change on sensor 2 | Detected |
| ------------- | ------------------ | -------- |
| Empty         | within ±0.005 V    | `empty`  |
| Black stone   | about +0.90 V      | `black`  |
| Black removed | within ±0.005 V    | `empty`  |
| White stone   | about −0.40 V      | `white`  |
| White removed | within ±0.005 V    | `empty`  |

Points 1 and 3 kept reading `black` and `white` throughout. In this run the empty sensors read about 1.82 V, compared with about 1.69 V in the tests above. The likely cause was a loose jumper wire, probably the shared ground: after all the jumpers were pushed in, with no magnets nearby, the readings returned to 1.67 V, 1.66 V, and 1.66 V. The script measures the empty voltage at startup, so detection still worked.

### Run the test

1. Wire each sensor to 3.3 V and GND, with its output on GP26, GP27, or GP28.
2. Clear the board, so the script can measure each sensor's empty voltage.
3. Open `src/main.py` in Thonny and run it on the Pico.

The script prints each sensor's voltage, its change from empty, and `empty`, `black`, or `white`, until you press Stop.

To record test measurements instead, set `MEASURE_ONLY = True` at the top of the file. The script then prints 50 rows of voltages, followed by the total and average for each sensor.

### Show the live board

`src/live_board.py` runs on your computer and draws the detected stones on a 3×3 board in real time. Only the three points with sensors can show a stone.

1. Set `MEASURE_ONLY = False` in `src/main.py`.
2. Quit Thonny, because only one program can use the Pico at a time.
3. Install the two packages it needs: `pip install pygame-ce mpremote`.
4. Clear the board, then run `python src/live_board.py`. It starts `src/main.py` on the Pico for you.

If the stones appear on the wrong points, change `SENSOR_POINTS` near the top of the file.

## Stage 1 multiplexer test

Stage 1 reads many sensors through CD74HC4067 multiplexers. `src/mux_test.py` is the first step: it reads the three stage 0 sensors through one multiplexer, so the voltages can be compared with the results above. It has only been checked with simulated sensors so far, not on the real Pico.

| Multiplexer pin | Connect to     |
| --------------- | -------------- |
| VCC             | Pico 3.3 V     |
| GND, EN         | Ground         |
| S0, S1, S2, S3  | GP10 to GP13   |
| SIG             | GP26           |
| C0, C1, C2      | Sensor outputs |

1. Unplug the Pico, and move the sensor outputs off GP26, GP27, and GP28.
2. Wire the multiplexer as shown, then plug the Pico back in.
3. Keep all magnets away, then open `src/mux_test.py` in Thonny and run it on the Pico.
4. Place a stone on one sensor at a time. Only that sensor's channel should change.

Channels C0 to C2 never switch S2 or S3. To test those wires too, move the sensor outputs to C4, C8, and C15, set `CHANNELS = [4, 8, 15]`, and run it again.

## Repository

- `src/main.py`: stage 0 stone detection and sensor test
- `src/live_board.py`: live 3×3 board for the stage 0 demo, run on a computer
- `src/mux_test.py`: stage 1 test that reads three sensors through one multiplexer
- `cad/`: 3D-print files for the stage 0 board, tray, and stone

## License

[MIT](LICENSE) © 2026 Yian Xie
