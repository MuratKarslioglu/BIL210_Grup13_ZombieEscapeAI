# ─────────────────────────────────────────
#  agent.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

from constants import AGENT, EMPTY
from astar import astar


class Agent:
    def __init__(self, start_pos, lives, total_parts):
        self.pos         = start_pos
        self.lives       = lives
        self.total_parts = total_parts
        self.collected        = set()
        self.path             = []
        self.state            = "collect"   # "collect" | "escape"
        self.alive            = True
        self.won              = False
        self._damage_cooldown = 0           # Hasar sonrası dokunulmazlık sayacı

    # ── DURUM ────────────────────────────
    @property
    def parts_collected(self):
        return len(self.collected)

    @property
    def all_parts_collected(self):
        return len(self.collected) >= self.total_parts

    # ── HEDEF BELİRLE ────────────────────
    def _get_target(self, part_positions, helicopter_pos, zombie_positions=None):
        """
        Tüm parçalar toplanmadıysa en yakın erişilebilir parçayı,
        hepsi toplandıysa helikopteri hedef alır.
        Zombi üstünde duran parçalar atlanır; zombi çekilince tekrar hedeflenir.
        """
        if not self.all_parts_collected:
            self.state = "collect"
            remaining  = [p for p in part_positions if p not in self.collected]
            if zombie_positions:
                # Zombisiz parçaları tercih et; hepsi doluysa sıradaki en yakını al
                clear = [p for p in remaining if p not in zombie_positions]
                if clear:
                    remaining = clear
            if not remaining:
                return helicopter_pos
            return min(remaining, key=lambda p: abs(p[0]-self.pos[0]) + abs(p[1]-self.pos[1]))
        self.state = "escape"
        return helicopter_pos

    # ── KARAR VER ────────────────────────
    def decide(self, game_map, part_positions, helicopter_pos,
               zombie_positions, boss_positions=None):
        """
        Her çağrıda A* sıfırdan hesaplanır — zombi ve yangın pozisyonları
        sürekli değiştiği için eski yol takip etmek yerine anlık optimal
        yol her zaman daha güvenlidir.

        Döndürür:
            (r, c) — bir sonraki hareket noktası
        """
        if not self.alive:
            return self.pos

        target    = self._get_target(part_positions, helicopter_pos, zombie_positions)
        self.path = astar(game_map, self.pos, target,
                          zombie_positions=zombie_positions,
                          boss_positions=boss_positions)

        if self.path and self.path[0] == self.pos:
            self.path.pop(0)

        return self.path[0] if self.path else self.pos

    # ── HAREKET ET ───────────────────────
    def move(self, new_pos, game_map, part_positions, helicopter_pos):
        """
        Ajani yeni konuma taşır.
        Parça varsa toplar, helikopterdeyse kazanır.
        """
        if not self.alive:
            return

        old_pos  = self.pos
        self.pos = new_pos

        # Grid güncelle
        if game_map.get(*old_pos) == AGENT:
            game_map.set(*old_pos, EMPTY)
        game_map.set(*new_pos, AGENT)

        # Parça topla
        if new_pos in part_positions and new_pos not in self.collected:
            self.collected.add(new_pos)

        # Helikoptere ulaştı mı?
        if new_pos == helicopter_pos and self.all_parts_collected:
            self.won   = True
            self.alive = False

        # Yoldan bu adımı çıkar
        if self.path and self.path[0] == new_pos:
            self.path.pop(0)

    # ── HASAR AL ─────────────────────────
    def take_damage(self):
        if self._damage_cooldown > 0:
            return          # Dokunulmazlık süresi devam ediyor
        self.lives -= 1
        self._damage_cooldown = 8   # 8 tur süre hasar almaz → kaçmak için zaman
        if self.lives <= 0:
            self.alive = False

    def tick_cooldown(self):
        if self._damage_cooldown > 0:
            self._damage_cooldown -= 1

    # ── DEBUG ─────────────────────────────
    def __repr__(self):
        return (f"Agent(pos={self.pos}, lives={self.lives}, "
                f"parts={self.parts_collected}/{self.total_parts}, "
                f"state={self.state})")
