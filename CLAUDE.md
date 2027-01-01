# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

SenseGo is a physical Go board that senses stones: a magnet in each stone, a linear Hall sensor under each point. README.md holds the staged plan, wiring tables and measured results. Each stage must pass its gate before the next one starts.

## Commands

There is no build step, linter config, dependency file or automated test suite. "Tests" in the README are hardware checks that Ian runs on the real board.

```sh
pip install pygame-ce mpremote

mpremote run src/main.py       # detect stones on the Pico (or run it from Thonny)
mpremote run src/mux_test.py   # stage 1 multiplexer check, needs different wiring
python src/live_board.py       # 3x3 viewer on the computer; starts main.py on the Pico itself
```

Only one program can hold the Pico's USB connection, so quit Thonny before using `mpremote` or the viewer.

Without a Pico, check the detection logic by stubbing `machine`, because `main.py` creates its ADC objects at import time. `mux_test.py` also needs stubs for `machine.Pin` and `time.sleep_us`.

```sh
PYTHONPATH=src python3 -c "
import sys; from unittest.mock import MagicMock
sys.modules['machine'] = MagicMock()
from main import Point
p = Point(1.65)
for v in [1.90] * 3: p.update(v)
assert p.state == 'black'"
```

A stubbed run does not verify the hardware. Say which of the two was done, as the README does.

## Architecture

The code runs in two places:

- **On the Pico (MicroPython):** `main.py` and `mux_test.py`. Use only modules MicroPython provides. Each file is sent on its own by `mpremote run`, so it must be self-contained: this is why `mux_test.py` repeats constants from `main.py`. Keep the repeated values in sync.
- **On the computer (CPython):** `live_board.py`.

**Detection (`main.py`):** voltages are judged by their change from each sensor's own empty reading, measured at startup with the board clear. A rise is black and a fall is white. `classify` applies hysteresis (`STONE_ON` / `STONE_OFF`), and `Point` adds debouncing (`STEADY_READINGS`) and slow drift tracking, which runs only while the point is empty. The thresholds come from the stage 0 measurements in the README, so a change to them needs new measurements. If all sensors' empty readings shift together, suspect a loose ground wire before the code.

**Printed rows are an interface:** `live_board.py` reads `main.py`'s output with the `READING` and `MEASURING` regexes. Changing the row format in `detect()` or `measure()` means updating those regexes too. The viewer needs `MEASURE_ONLY = False`, which is also the value to commit.

**`SENSOR_POINTS` in `live_board.py`** matches how Ian's sensors are physically laid out (sensor 1 at the bottom right), so the reversed order is intentional.

The Raspberry Pi bridge, LEDs, and the LucidTree and LucidGo connections in the README's data flow are planned for stage 2 and do not exist yet.

## Conventions

- Commit messages use conventional commits, including a `cad:` type for changes under `cad/`.
- Keep README tables aligned in the source, since Ian's editor realigns them.
- When a stage or hardware check finishes, update the README's status line, its results, and the "SenseGo today" column of the Saiboard comparison.
