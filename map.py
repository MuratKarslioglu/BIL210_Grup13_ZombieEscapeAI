# ─────────────────────────────────────────
#  map.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

import random
import numpy as np
from constants import (
    DIFFICULTY,
    EMPTY, OBSTACLE, FIRE, TRAP, PART, HELICOPTER, AGENT, WANDERER, BOSS,
    COST, FIRE_SPREAD_CHANCE,
)


class GameMap:
    def __init__(self, difficulty: str):
        cfg              = DIFFICULTY[difficulty]
        self.size        = cfg["grid"]
        self.parts       = cfg["parts"]
        self.fire_count  = cfg["fire_tiles"]
        self.trap_count  = cfg["trap_tiles"]

        self.grid = np.zeros((self.size, self.size), dtype=int)

        self.agent_start     = None
        self.helicopter_pos  = None
        self.part_positions  = []
        self.wanderer_starts = []
        self.boss_starts     = []

        self._generate(cfg)

    # ── KORUNAN ALAN ─────────────────────
    def _safe_zone(self, positions):
        protected = set(positions)
        for pos in positions:
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]:
                nr, nc = pos[0]+dr, pos[1]+dc
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    protected.add((nr, nc))
        return protected

    # ── GUARANTEED PATH ──────────────────
    def _carve_path(self, start, goal):
        r, c    = start
        gr, gc  = goal
        path_cells = set()
        path_cells.add((r, c))

        for _ in range(self.size * self.size * 4):
            if (r, c) == goal:
                break
            choices = []
            if r < gr:
                choices.append((1,  0))
            if r > gr:
                choices.append((-1, 0))
            if c < gc:
                choices.append((0,  1))
            if c > gc:
                choices.append((0, -1))
            if random.random() < 0.3:
                choices = [(-1,0),(1,0),(0,-1),(0,1)]
            random.shuffle(choices)
            for dr, dc in choices:
                nr, nc = r+dr, c+dc
                if self.in_bounds(nr, nc):
                    r, c = nr, nc
                    path_cells.add((r, c))
                    break

        return path_cells

    # ── HARITA ÜRETME ────────────────────
    def _generate(self, cfg):
        size = self.size

        self.agent_start    = (1, 1)
        self.helicopter_pos = (size - 2, size - 2)

        guaranteed_path = self._carve_path(self.agent_start, self.helicopter_pos)
        safe            = self._safe_zone([self.agent_start, self.helicopter_pos])
        protected       = safe | guaranteed_path

        # Engelleri yerleştir
        for r in range(size):
            for c in range(size):
                if (r, c) not in protected:
                    if random.random() < 0.20:
                        self.grid[r][c] = OBSTACLE

        # Sabit konumlar
        self.grid[1][1]           = AGENT
        self.grid[size-2][size-2] = HELICOPTER

        # Boş hücreler
        free = set()
        for r in range(size):
            for c in range(size):
                if self.grid[r][c] == EMPTY and (r, c) not in safe:
                    free.add((r, c))

        # Parça, yangın, tuzak
        self.part_positions = self._place_in_free(PART, cfg["parts"],       set(free))
        self._place_in_free(FIRE, cfg["fire_tiles"],  set(free))
        self._place_in_free(TRAP, cfg["trap_tiles"],  set(free))

        # Zombiler — ajandan uzağa
        zombie_free = set()
        for r in range(size):
            for c in range(size):
                if self.grid[r][c] == EMPTY:
                    dist = abs(r - 1) + abs(c - 1)
                    if dist > size // 2:
                        zombie_free.add((r, c))

        self.wanderer_starts = self._place_in_free(
            WANDERER, cfg["wanderer_zombies"], set(zombie_free))
        self.boss_starts = self._place_in_free(
            BOSS, cfg["boss_zombies"], set(zombie_free))

    def _place_in_free(self, item_type, count, free_set: set):
        placed     = []
        candidates = list(free_set)
        random.shuffle(candidates)
        for pos in candidates:
            if len(placed) >= count:
                break
            r, c = pos
            if self.grid[r][c] == EMPTY:
                self.grid[r][c] = item_type
                free_set.discard(pos)
                placed.append(pos)
        return placed

    # ── YOL VAR MI? (BFS) ────────────────
    def _path_exists(self, start, goal):
        from collections import deque
        visited = set()
        queue   = deque([start])
        visited.add(start)
        while queue:
            r, c = queue.popleft()
            if (r, c) == goal:
                return True
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                nr, nc = r+dr, c+dc
                if (self.in_bounds(nr, nc)
                        and (nr, nc) not in visited
                        and self.grid[nr][nc] != OBSTACLE):
                    visited.add((nr, nc))
                    queue.append((nr, nc))
        return False

    # ── HARİTAYA ERİŞİM ──────────────────
    def get(self, r, c):
        return self.grid[r][c]

    def set(self, r, c, value):
        self.grid[r][c] = value

    def in_bounds(self, r, c):
        return 0 <= r < self.size and 0 <= c < self.size

    def is_walkable(self, r, c, ignore_types=None):
        if not self.in_bounds(r, c):
            return False
        cell     = self.grid[r][c]
        passable = {EMPTY, PART, HELICOPTER, AGENT, WANDERER, BOSS, FIRE, TRAP}
        if ignore_types:
            passable.update(ignore_types)
        return cell in passable

    def neighbors(self, r, c, ignore_types=None):
        result = []
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if self.is_walkable(nr, nc, ignore_types):
                result.append((nr, nc))
        return result

    def cell_cost(self, r, c):
        cell = self.grid[r][c]
        return COST.get(cell, 1)

    # ── DİNAMİK ORTAM ────────────────────
    def spread_fire(self):
        new_fires = []
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == FIRE:
                    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                        nr, nc = r+dr, c+dc
                        if (self.in_bounds(nr, nc)
                                and self.grid[nr][nc] == EMPTY
                                and random.random() < FIRE_SPREAD_CHANCE):
                            new_fires.append((nr, nc))
        for r, c in new_fires:
            self.grid[r][c] = FIRE

    # ── DEBUG ─────────────────────────────
    def print_ascii(self):
        symbols = {
            EMPTY:      '·',
            OBSTACLE:   '█',
            FIRE:       'F',
            TRAP:       'T',
            PART:       'P',
            HELICOPTER: 'H',
            AGENT:      'A',
            WANDERER:   'W',
            BOSS:       'B',
        }
        print('┌' + '───' * self.size + '┐')
        for row in self.grid:
            print('│ ' + '  '.join(symbols.get(c, '?') for c in row) + ' │')
        print('└' + '───' * self.size + '┘')
