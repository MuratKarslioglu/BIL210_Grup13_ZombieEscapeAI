# ─────────────────────────────────────────
#  game.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

from constants import *
from map import GameMap
from agent import Agent
from zombie import WandererZombie, BossZombie


class Game:
    def __init__(self, difficulty: str):
        self.difficulty = difficulty
        cfg             = DIFFICULTY[difficulty]

        self.map = GameMap(difficulty)

        self.agent = Agent(
            start_pos   = self.map.agent_start,
            lives       = cfg["lives"],
            total_parts = cfg["parts"]
        )

        self.wanderers = [
            WandererZombie(pos, detect_range=cfg["wanderer_detect"])
            for pos in self.map.wanderer_starts
        ]
        self.bosses = [
            BossZombie(pos, chase_range=cfg["boss_chase_range"])
            for pos in self.map.boss_starts
        ]

        self.part_positions      = list(self.map.part_positions)
        self.turn                = 0
        self.result              = RESULT_PLAY
        self.score               = 0
        self.manual_move         = None
        self.agent_move_interval = cfg["agent_move_interval"]
        self.boss_move_interval  = cfg["boss_move_interval"]

    # ── YARDIMCI ─────────────────────────
    def _zombie_positions(self):
        return {e.pos for e in self._all_enemies() if e.alive}

    def _all_enemies(self):
        return ([w for w in self.wanderers if w.alive] +
                [b for b in self.bosses    if b.alive])

    # ── TUR ──────────────────────────────
    def step(self):
        if self.result != RESULT_PLAY:
            return

        self.turn += 1
        z_positions = self._zombie_positions()

        # 1. Ajan hareketi
        # Manuel girişte her zaman hareket et; AI modunda sadece kendi intervalinde
        agent_turn = (self.turn % self.agent_move_interval == 0)
        if self.manual_move:
            next_pos         = self.manual_move
            self.manual_move = None
        elif agent_turn:
            b_positions = {b.pos for b in self.bosses if b.alive}
            next_pos = self.agent.decide(
                self.map,
                self.part_positions,
                self.map.helicopter_pos,
                z_positions,
                boss_positions=b_positions,
            )
        else:
            next_pos = self.agent.pos   # Bu tur zombiler hareket eder, ajan bekler

        if (next_pos != self.agent.pos
                and self.map.is_walkable(*next_pos)
                and next_pos not in z_positions):
            self.agent.move(
                next_pos,
                self.map,
                self.part_positions,
                self.map.helicopter_pos
            )

        self.part_positions = [
            p for p in self.part_positions
            if p not in self.agent.collected
        ]

        # 2. Zombi hareketleri
        for w in self.wanderers:
            if w.alive:
                w.move(self.map, self.agent.pos)

        # Boss her boss_move_interval turda bir hareket eder — ajan ile eşit hız
        if self.turn % self.boss_move_interval == 0:
            wanderer_pos = {w.pos for w in self.wanderers if w.alive}
            for b in self.bosses:
                if b.alive:
                    other_z = wanderer_pos | {
                        bb.pos for bb in self.bosses if bb.alive and bb is not b
                    }
                    b.move(self.map, self.agent.pos, other_z)

        # 3. Hasar kontrolü — cooldown varsa hasar almaz, kaçmak için zaman kazanır
        self.agent.tick_cooldown()
        for enemy in self._all_enemies():
            if enemy.is_adjacent(self.agent.pos):
                self.agent.take_damage()
                break

        # 4. Dinamik ortam — sadece yangın yayılır; yeniden planlama
        #    her adımda decide() içinde otomatik gerçekleşiyor
        if self.turn % REPLAN_INTERVAL == 0:
            self.map.spread_fire()

        # 5. Oyun sonu
        self._check_result()

    def _check_result(self):
        if self.agent.won:
            self.result = RESULT_WIN
            self._calc_score()
        elif not self.agent.alive:
            self.result = RESULT_LOSE

    def _calc_score(self):
        base       = 10000
        turn_pen   = self.turn * 10
        life_bonus = self.agent.lives * 500
        self.score = max(0, base - turn_pen + life_bonus)

    # ── KLAVYE ───────────────────────────
    def set_manual_move(self, direction):
        r, c  = self.agent.pos
        moves = {
            'up':    (r-1, c),
            'down':  (r+1, c),
            'left':  (r,   c-1),
            'right': (r,   c+1),
        }
        target = moves.get(direction)
        if target and self.map.is_walkable(*target):
            self.manual_move = target

    # ── DURUM ────────────────────────────
    def status(self):
        return {
            "turn":      self.turn,
            "result":    self.result,
            "agent_pos": self.agent.pos,
            "lives":     self.agent.lives,
            "parts":     f"{self.agent.parts_collected}/{self.agent.total_parts}",
            "state":     self.agent.state,
            "score":     self.score,
            "wanderers": len([w for w in self.wanderers if w.alive]),
            "bosses":    len([b for b in self.bosses    if b.alive]),
        }

    def print_status(self):
        s = self.status()
        print(f"Tur:{s['turn']:3} | "
              f"Konum:{s['agent_pos']} | "
              f"Can:{s['lives']} | "
              f"Parça:{s['parts']} | "
              f"W:{s['wanderers']} B:{s['bosses']} | "
              f"Sonuç:{s['result']}")