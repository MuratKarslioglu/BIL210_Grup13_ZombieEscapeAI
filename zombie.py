# ─────────────────────────────────────────
#  zombie.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

import random
from constants import EMPTY, AGENT, WANDERER, BOSS
from greedy import greedy_next_move
from astar import astar


class WandererZombie:
    """
    Gezgin Zombi — Normalde rastgele dolaşır (tam hız).
    Ajan detect_range kare yaklaşınca Greedy BFS ile takip eder;
    takip hızı ajanla eşitlenir (her 2 turda bir) — böylece ajan kaçış şansına sahip olur.
    """
    def __init__(self, pos, detect_range=2):
        self.pos          = pos
        self.alive        = True
        self.detect_range = detect_range
        self.chasing       = False
        self._chase_counter = 0    # Takipte her 3 turda 1 hareket → ajan kaçabilir

    def _manhattan(self, a, b):
        return abs(a[0]-b[0]) + abs(a[1]-b[1])

    def move(self, game_map, target_pos):
        if not self.alive:
            return

        dist         = self._manhattan(self.pos, target_pos)
        self.chasing = dist <= self.detect_range

        if self.chasing:
            # Takip hızı: her 3 turda 1 adım — ajan 2 turda 1 adımla kaçabilir
            self._chase_counter = (self._chase_counter + 1) % 3
            if self._chase_counter != 0:
                return
            next_pos = self._chase(game_map, target_pos)
        else:
            self._chase_counter = 0    # Serbest gezinirken sayacı sıfırla
            next_pos = self._wander(game_map)

        if next_pos and next_pos != self.pos:
            old_pos  = self.pos
            self.pos = next_pos
            if game_map.get(*old_pos) == WANDERER:
                game_map.set(*old_pos, EMPTY)
            game_map.set(*next_pos, WANDERER)

    def _wander(self, game_map):
        neighbors = game_map.neighbors(*self.pos)
        valid = [n for n in neighbors
                 if game_map.get(*n) not in (AGENT, WANDERER, BOSS)]
        return random.choice(valid) if valid else self.pos

    def _chase(self, game_map, target_pos):
        """Greedy BFS ile takip — A*'dan daha az akıllı."""
        next_pos = greedy_next_move(game_map, self.pos, target_pos)
        if game_map.get(*next_pos) in (AGENT, WANDERER, BOSS):
            return self.pos
        return next_pos

    def is_adjacent(self, pos):
        return abs(self.pos[0]-pos[0]) + abs(self.pos[1]-pos[1]) == 1

    def __repr__(self):
        return f"Wanderer(pos={self.pos}, chasing={self.chasing})"


class BossZombie:
    """
    Boss Zombi — A* ile akıllı takip.
    Her adımda yolunu yeniden hesaplar; diğer zombilerden dolaşır.
    chase_range dışındaysa bekler.
    """
    def __init__(self, pos, chase_range=999):
        self.pos         = pos
        self.alive       = True
        self.chase_range = chase_range

    def _manhattan(self, a, b):
        return abs(a[0]-b[0]) + abs(a[1]-b[1])

    def move(self, game_map, target_pos, other_zombie_positions=None):
        if not self.alive:
            return
        if self._manhattan(self.pos, target_pos) > self.chase_range:
            return

        # Her adımda sıfırdan hesapla — tıkanma olmaz, diğer zombileri aşar
        blocked = other_zombie_positions or set()
        path    = astar(game_map, self.pos, target_pos, blocked_positions=blocked)

        if path and path[0] == self.pos:
            path.pop(0)
        if not path:
            return

        next_pos = path[0]
        if game_map.get(*next_pos) not in (AGENT, WANDERER, BOSS):
            old_pos  = self.pos
            self.pos = next_pos
            if game_map.get(*old_pos) == BOSS:
                game_map.set(*old_pos, EMPTY)
            game_map.set(*next_pos, BOSS)


    def is_adjacent(self, pos):
        return abs(self.pos[0]-pos[0]) + abs(self.pos[1]-pos[1]) == 1

    def __repr__(self):
        return f"BossZombie(pos={self.pos})"
