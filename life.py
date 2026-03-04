#!/usr/bin/env python3
"""
Conway's Game of Life
=====================

4 règles. C'est tout.
Et pourtant : des planeurs qui traversent l'infini, des oscillateurs
qui pulsent comme des coeurs, des structures qui se reproduisent.

L'émergence à l'état pur.

    1. Une cellule morte avec exactement 3 voisins vivants naît.
    2. Une cellule vivante avec 2 ou 3 voisins survit.
    3. Toute autre cellule vivante meurt.
    4. Toute autre cellule morte reste morte.

Usage:
    python3 life.py              # Pattern aléatoire
    python3 life.py glider       # Un planeur classique
    python3 life.py pulsar       # Un oscillateur (période 3)
    python3 life.py gosper       # Le canon de Gosper (génère des planeurs à l'infini)
    python3 life.py methuselah   # R-pentomino : 1103 générations depuis 5 cellules
"""

import sys
import time
import os
import random

# ── Patterns ──────────────────────────────────────────────────────────────────

PATTERNS = {
    "glider": {
        "desc": "Le planeur — se déplace en diagonale indéfiniment",
        "cells": [
            (0, 1), (1, 2), (2, 0), (2, 1), (2, 2)
        ],
    },
    "pulsar": {
        "desc": "Le pulsar — oscille avec une période de 3",
        "cells": [
            (2,4),(2,5),(2,6),(2,10),(2,11),(2,12),
            (4,2),(4,7),(4,9),(4,14),
            (5,2),(5,7),(5,9),(5,14),
            (6,2),(6,7),(6,9),(6,14),
            (7,4),(7,5),(7,6),(7,10),(7,11),(7,12),
            (9,4),(9,5),(9,6),(9,10),(9,11),(9,12),
            (10,2),(10,7),(10,9),(10,14),
            (11,2),(11,7),(11,9),(11,14),
            (12,2),(12,7),(12,9),(12,14),
            (14,4),(14,5),(14,6),(14,10),(14,11),(14,12),
        ],
    },
    "gosper": {
        "desc": "Le canon de Gosper — génère un planeur toutes les 30 générations",
        "cells": [
            (5,1),(5,2),(6,1),(6,2),
            (5,11),(6,11),(7,11),(4,12),(8,12),(3,13),(9,13),(3,14),(9,14),
            (6,15),(4,16),(8,16),(5,17),(6,17),(7,17),(6,18),
            (3,21),(4,21),(5,21),(3,22),(4,22),(5,22),(2,23),(6,23),
            (1,25),(2,25),(6,25),(7,25),
            (3,35),(4,35),(3,36),(4,36),
        ],
    },
    "methuselah": {
        "desc": "R-pentomino — 5 cellules qui évoluent pendant 1103 générations",
        "cells": [
            (0,1),(0,2),(1,0),(1,1),(2,1)
        ],
    },
}

# ── Moteur ────────────────────────────────────────────────────────────────────

def step(alive: set) -> set:
    """Une génération. 4 règles. Le reste est de la poésie."""
    neighbor_count: dict = {}
    for (r, c) in alive:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nb = (r + dr, c + dc)
                neighbor_count[nb] = neighbor_count.get(nb, 0) + 1

    return {
        cell for cell, count in neighbor_count.items()
        if count == 3 or (count == 2 and cell in alive)
    }

# ── Affichage ─────────────────────────────────────────────────────────────────

ALIVE = "█"
DEAD  = "·"

def render(alive: set, rows: int, cols: int, gen: int, desc: str):
    # Centrage du pattern
    if alive:
        min_r = min(r for r, c in alive)
        max_r = max(r for r, c in alive)
        min_c = min(c for r, c in alive)
        max_c = max(c for r, c in alive)
        offset_r = (rows - (max_r - min_r + 1)) // 2 - min_r
        offset_c = (cols - (max_c - min_c + 1)) // 2 - min_c
    else:
        offset_r = offset_c = 0

    grid = [[DEAD] * cols for _ in range(rows)]
    for (r, c) in alive:
        rr, cc = r + offset_r, c + offset_c
        if 0 <= rr < rows and 0 <= cc < cols:
            grid[rr][cc] = ALIVE

    lines = ["".join(row) for row in grid]
    print("\033[H\033[J", end="")  # clear screen
    print(f"\033[1m  Conway's Game of Life\033[0m   génération {gen:>5}   cellules vivantes: {len(alive)}")
    print(f"  \033[2m{desc}\033[0m")
    print()
    print("\n".join("  " + line for line in lines))
    print()
    print("  \033[2mCtrl+C pour quitter\033[0m")

# ── Main ──────────────────────────────────────────────────────────────────────

def random_pattern(rows: int, cols: int, density: float = 0.3) -> set:
    return {
        (r, c)
        for r in range(rows)
        for c in range(cols)
        if random.random() < density
    }

def center_pattern(cells: list, rows: int, cols: int) -> set:
    min_r = min(r for r, c in cells)
    max_r = max(r for r, c in cells)
    min_c = min(c for r, c in cells)
    max_c = max(c for r, c in cells)
    dr = rows // 2 - (max_r + min_r) // 2
    dc = cols // 2 - (max_c + min_c) // 2
    return {(r + dr, c + dc) for r, c in cells}

def main():
    rows = 36
    cols = 100

    arg = sys.argv[1].lower() if len(sys.argv) > 1 else "random"

    if arg == "random" or arg not in PATTERNS:
        alive = random_pattern(rows, cols)
        desc = "Pattern aléatoire — chaque run est unique"
    else:
        pattern = PATTERNS[arg]
        alive = center_pattern(pattern["cells"], rows, cols)
        desc = pattern["desc"]

    gen = 0
    try:
        while True:
            render(alive, rows, cols, gen, desc)
            alive = step(alive)
            gen += 1
            time.sleep(0.08)
            if not alive:
                render(alive, rows, cols, gen, desc)
                print("  \033[33mExtinction totale.\033[0m")
                break
    except KeyboardInterrupt:
        print("\n\n  À bientôt.\n")

if __name__ == "__main__":
    main()
