#!/usr/bin/env python3
"""Colourful pipes that wander around your terminal. Press q to quit."""
import argparse
import curses
import random

# Directions: 0 = up, 1 = right, 2 = down, 3 = left
MOVES = [(0, -1), (1, 0), (0, 1), (-1, 0)]
STRAIGHT = ["┃", "━", "┃", "━"]
CORNERS = {
    (0, 1): "┏", (0, 3): "┓",
    (1, 0): "┛", (1, 2): "┓",
    (2, 1): "┗", (2, 3): "┛",
    (3, 0): "┗", (3, 2): "┏",
}


def new_pipe(width, height, colours):
    return {
        "x": random.randrange(width),
        "y": random.randrange(height),
        "dir": random.randrange(4),
        "colour": random.randint(1, colours),
    }


def run(screen, args):
    curses.curs_set(0)
    curses.use_default_colors()
    colours = min(6, curses.COLORS - 1)
    for i in range(1, colours + 1):
        curses.init_pair(i, i, -1)
    screen.nodelay(True)

    size = None
    pipes = []
    drawn = 0

    while screen.getch() not in (ord("q"), ord("Q")):
        height, width = screen.getmaxyx()
        # Start fresh if the window was resized or is getting full
        if (width, height) != size or drawn > width * height:
            size = (width, height)
            screen.erase()
            pipes = [new_pipe(width, height, colours) for _ in range(args.pipes)]
            drawn = 0

        for pipe in pipes:
            old = pipe["dir"]
            if random.random() < args.turn:
                pipe["dir"] = (old + random.choice([1, 3])) % 4
            new = pipe["dir"]
            char = STRAIGHT[new] if new == old else CORNERS[(old, new)]

            try:
                screen.addstr(pipe["y"], pipe["x"], char,
                              curses.color_pair(pipe["colour"]) | curses.A_BOLD)
            except curses.error:
                pass  # curses complains about the bottom-right corner

            dx, dy = MOVES[new]
            x, y = pipe["x"] + dx, pipe["y"] + dy
            if not (0 <= x < width and 0 <= y < height):
                pipe["colour"] = random.randint(1, colours)
            pipe["x"], pipe["y"] = x % width, y % height
            drawn += 1

        screen.refresh()
        curses.napms(1000 // args.speed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-p", "--pipes", type=int, default=3,
                        help="number of pipes, 1 to 50 (default: 3)")
    parser.add_argument("-s", "--speed", type=int, default=30,
                        help="steps per second, 1 to 100 (default: 30)")
    parser.add_argument("-t", "--turn", type=float, default=0.15,
                        help="chance of turning, 0 to 1 (default: 0.15)")
    args = parser.parse_args()
    args.pipes = min(max(args.pipes, 1), 50)
    args.speed = min(max(args.speed, 1), 100)
    try:
        curses.wrapper(run, args)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
