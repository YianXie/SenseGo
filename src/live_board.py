"""Show the stones that main.py detects on a 3x3 board, live.

Runs on the computer, not on the Pico. It starts src/main.py on the Pico over
USB and draws what it prints. Close Thonny first: only one program can use the
Pico at a time.

    pip install pygame-ce mpremote
    python src/live_board.py
"""

import re
import subprocess
import sys
import threading
from pathlib import Path

import pygame

# Where sensors 1, 2 and 3 sit on the board, as (column, row) from the top left.
# Reverse the order if the stones appear mirrored.
SENSOR_POINTS = [(2, 2), (1, 2), (0, 2)]

SIZE = 3
SPACING = 200  # pixels between lines
MARGIN = 130
BOARD = 2 * MARGIN + (SIZE - 1) * SPACING
PANEL = 110  # height of the readings under the board
STONE = 95  # stone radius
SMOOTH = 4  # draw shapes this many times larger, then shrink them

WOOD = (222, 184, 120)
LINE = (60, 42, 22)
PANEL_COLOR = (38, 34, 30)
TEXT = (240, 234, 224)
MUTED = (170, 160, 146)

# One sensor in a row from main.py, such as "2.751 V (+1.053) black".
READING = re.compile(r"[\d.]+ V \(([+-][\d.]+)\) (black|white|empty)")
MEASURING = re.compile(r"[\d.]+ V [\d.]+ V")


class Pico:
    """Runs main.py on the Pico and keeps its newest output."""

    def __init__(self):
        self.readings = []  # (change, state) for each sensor
        self.messages = ["Connecting to the Pico..."]  # the last two lines
        self.process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "mpremote",
                "run",
                str(Path(__file__).with_name("main.py")),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.process.stdout:
            line = line.strip()
            if not line:
                continue
            print(line, flush=True)
            found = READING.findall(line)
            if len(found) == len(SENSOR_POINTS):
                self.readings = found
            elif MEASURING.match(line):
                self.messages = ["Set MEASURE_ONLY = False in main.py."]
            else:
                self.messages = [*self.messages[-1:], line]
        # main.py stopped or the cable came out, so don't leave old stones up.
        self.readings = []

    def stop(self):
        self.process.terminate()


def position(point):
    return MARGIN + point[0] * SPACING, MARGIN + point[1] * SPACING


def draw_stone(color, edge, shine):
    """Return a picture of one stone, lit from the top left."""
    radius = STONE * SMOOTH
    image = pygame.Surface((2 * radius, 2 * radius), pygame.SRCALPHA)
    pygame.draw.circle(image, edge, (radius, radius), radius)
    steps = 60
    for step in range(steps):
        part = step / steps
        shade = pygame.Color(color).lerp(shine, part**2)
        center = radius - radius * 0.35 * part
        pygame.draw.circle(
            image, shade, (center, center), (radius - 1.5 * SMOOTH) * (1 - part)
        )
    return pygame.transform.smoothscale(image, (2 * STONE, 2 * STONE))


def draw_shadow():
    size = 2 * STONE + 30
    image = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(image, (40, 25, 10, 110), (size / 2, size / 2), STONE)
    return pygame.transform.gaussian_blur(image, 6)


def draw_board():
    image = pygame.Surface((BOARD, BOARD))
    image.fill(WOOD)
    for i in range(SIZE):
        pygame.draw.line(image, LINE, position((i, 0)), position((i, SIZE - 1)), 3)
        pygame.draw.line(image, LINE, position((0, i)), position((SIZE - 1, i)), 3)
    return image


def main():
    pygame.display.init()
    pygame.font.init()
    screen = pygame.display.set_mode((BOARD, BOARD + PANEL))
    pygame.display.set_caption("SenseGo: live board")
    big = pygame.font.Font(None, 38)
    small = pygame.font.Font(None, 28)

    board = draw_board()
    shadow = draw_shadow()
    stones = {
        "black": draw_stone((22, 22, 25), (8, 8, 10), (105, 105, 112)),
        "white": draw_stone((226, 223, 214), (150, 145, 135), (255, 255, 255)),
    }

    pico = Pico()
    clock = pygame.time.Clock()
    try:
        while not any(e.type == pygame.QUIT for e in pygame.event.get()):
            screen.blit(board, (0, 0))
            pygame.draw.rect(screen, PANEL_COLOR, (0, BOARD, BOARD, PANEL))

            readings = pico.readings
            for index, (change, state) in enumerate(readings):
                if state in stones:
                    x, y = position(SENSOR_POINTS[index])
                    screen.blit(shadow, shadow.get_rect(center=(x + 4, y + 7)))
                    screen.blit(stones[state], stones[state].get_rect(center=(x, y)))

                x = MARGIN + index * SPACING
                name = big.render(state, True, TEXT)
                detail = small.render(f"Sensor {index + 1}: {change} V", True, MUTED)
                screen.blit(name, name.get_rect(center=(x, BOARD + 38)))
                screen.blit(detail, detail.get_rect(center=(x, BOARD + 76)))

            if not readings:
                message = small.render(
                    "\n".join(pico.messages), True, TEXT, None, BOARD - 40
                )
                screen.blit(message, message.get_rect(midleft=(20, BOARD + PANEL / 2)))

            pygame.display.flip()
            clock.tick(30)
    finally:
        pico.stop()
        pygame.quit()


if __name__ == "__main__":
    main()
