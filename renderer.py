# ─────────────────────────────────────────
#  renderer.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

import pygame
from constants import *


class Renderer:
    def __init__(self, grid_size):
        self.grid_size  = grid_size
        self.tile       = TILE_SIZE
        self.width      = grid_size * TILE_SIZE
        self.height     = grid_size * TILE_SIZE + UI_HEIGHT
        self.fps        = FPS_DEFAULT
        self.show_path  = True

        pygame.init()
        pygame.display.set_caption("Zombie Escape AI — BIL210 Grup 13")
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock  = pygame.time.Clock()

        self.font_large  = pygame.font.SysFont("monospace", 22, bold=True)
        self.font_medium = pygame.font.SysFont("monospace", 16)
        self.font_small  = pygame.font.SysFont("monospace", 13)

    # ── HIZ KONTROLÜ ─────────────────────
    def speed_up(self):
        self.fps = min(self.fps + 1, FPS_MAX)

    def speed_down(self):
        self.fps = max(self.fps - 1, FPS_MIN)

    def toggle_path(self):
        self.show_path = not self.show_path

    # ── ANA ÇIZIM ────────────────────────
    def draw(self, game):
        self.screen.fill(DARK_GRAY)
        self._draw_grid(game)
        if self.show_path:
            self._draw_path(game)
        self._draw_ui(game)
        pygame.display.flip()

    # ── GRİD ─────────────────────────────
    def _draw_grid(self, game):
        gmap = game.map
        t    = self.tile

        color_map = {
            EMPTY:      DARK_GRAY,
            OBSTACLE:   BROWN,
            FIRE:       ORANGE,
            TRAP:       PURPLE,
            PART:       CYAN,
            HELICOPTER: BLUE,
            AGENT:      GREEN,
            WANDERER:   YELLOW_GREEN,
            BOSS:       DARK_RED,
        }

        label_map = {
            PART:       "P",
            HELICOPTER: "H",
            AGENT:      "A",
            WANDERER:   "W",
            BOSS:       "B",
            FIRE:       "F",
            TRAP:       "T",
        }

        # Açık zemin renkli tile'lar için koyu etiket okunabilirliği artırır
        dark_label = {AGENT, WANDERER, PART, HELICOPTER}

        for r in range(gmap.size):
            for c in range(gmap.size):
                cell  = gmap.get(r, c)
                color = color_map.get(cell, DARK_GRAY)
                rect  = pygame.Rect(c*t, r*t, t-1, t-1)

                pygame.draw.rect(self.screen, color, rect, border_radius=3)

                # Varlık tile'larına ince parlak çerçeve — öne çıkarma
                if cell in (AGENT, WANDERER, BOSS, PART, HELICOPTER):
                    glow = tuple(min(255, v + 55) for v in color)
                    pygame.draw.rect(self.screen, glow, rect, 1, border_radius=3)
                else:
                    pygame.draw.rect(self.screen, GRAY, rect, 1, border_radius=3)

                if cell in label_map:
                    txt_color = (15, 15, 15) if cell in dark_label else WHITE
                    label = self.font_small.render(label_map[cell], True, txt_color)
                    lx    = c*t + (t - label.get_width())  // 2
                    ly    = r*t + (t - label.get_height()) // 2
                    self.screen.blit(label, (lx, ly))

    # ── YOL GÖRSELLEŞTİRME ───────────────
    def _draw_path(self, game):
        path = game.agent.path
        t    = self.tile
        for pos in path:
            r, c = pos
            cell = game.map.get(r, c)
            if cell in (EMPTY, FIRE, TRAP):
                rect = pygame.Rect(c*t + t//4, r*t + t//4, t//2, t//2)
                pygame.draw.rect(self.screen, YELLOW, rect, border_radius=3)

    # ── UI PANELİ ────────────────────────
    def _draw_ui(self, game):
        s   = game.status()
        t   = self.tile
        top = self.grid_size * t

        pygame.draw.rect(self.screen, UI_BG, pygame.Rect(0, top, self.width, UI_HEIGHT))
        pygame.draw.line(self.screen, GRAY, (0, top), (self.width, top), 2)

        # ── SOL BLOK — oyun bilgileri ─────
        left_lines = [
            (f"TUR  : {s['turn']}",                UI_TEXT),
            (f"PARCA: {s['parts']}",               CYAN),
            (f"DURUM: {s['state'].upper()}",        UI_ACCENT),
            (f"SKOR : {s['score']}",                YELLOW),
        ]
        for i, (line, color) in enumerate(left_lines):
            surf = self.font_small.render(line, True, color)
            self.screen.blit(surf, (12, top + 8 + i * 18))

        # ── ORTA BLOK — can + zombi sayısı ─
        cx = self.width // 2

        # Canlar
        can_label = self.font_small.render("CAN:", True, UI_TEXT)
        self.screen.blit(can_label, (cx - 100, top + 10))
        for i in range(game.agent.lives):
            hx = cx - 65 + i * 22
            hy = top + 8
            pygame.draw.polygon(self.screen, RED, [
                (hx+10, hy+4),(hx+18, hy),(hx+22, hy+6),
                (hx+10, hy+18),(hx-2,  hy+6),(hx+2,  hy),
            ])

        # Zombi sayıları
        w_surf = self.font_small.render(
            f"W: {s['wanderers']}  B: {s['bosses']}", True, YELLOW_GREEN)
        self.screen.blit(w_surf, (cx - 40, top + 38))

        # Hız
        fps_surf = self.font_small.render(
            f"HIZ: {self.fps}  (-/+)", True, UI_DIM)
        self.screen.blit(fps_surf, (cx - 40, top + 58))

        # ── SAĞ BLOK — sonuç + legend ─────
        if s['result'] == RESULT_WIN:
            msg, color = "KAZANDIN!", GREEN
        elif s['result'] == RESULT_LOSE:
            msg, color = "OYUN BITTI", RED
        else:
            msg, color = "OYNUYOR...", LIGHT_GRAY

        msg_surf = self.font_large.render(msg, True, color)
        self.screen.blit(msg_surf, (self.width - msg_surf.get_width() - 12, top + 8))

        # Kısaltma legend
        legend_lines = [
            ("A=Ajan  H=Helikopter  P=Parça", UI_DIM),
            ("W=Gezgin  B=Boss  F=Yangın  T=Tuzak", UI_DIM),
            ("SPACE=AI/Manuel  P=Yol  -/+=Hiz  R=Yeniden", UI_DIM),
        ]
        for i, (line, color) in enumerate(legend_lines):
            surf = self.font_small.render(line, True, color)
            self.screen.blit(surf, (12, top + 76 + i * 14))

    # ── MENÜ EKRANI ──────────────────────
    def draw_menu(self):
        self.screen.fill(DARK_GRAY)

        title = self.font_large.render("ZOMBIE ESCAPE AI", True, GREEN)
        sub   = self.font_medium.render("BIL210 — Grup 13", True, LIGHT_GRAY)
        self.screen.blit(title, (self.width//2 - title.get_width()//2, 60))
        self.screen.blit(sub,   (self.width//2 - sub.get_width()//2,   100))

        options = [
            ("1  —  KOLAY",  GREEN),
            ("2  —  ORTA",   YELLOW),
            ("3  —  ZOR",    RED),
        ]
        for i, (text, color) in enumerate(options):
            surf = self.font_large.render(text, True, color)
            self.screen.blit(surf, (self.width//2 - surf.get_width()//2, 180 + i * 60))

        # Legend
        legend = [
            ("A = Ajan (Yesil)       H = Helikopter (Mavi)", UI_TEXT),
            ("W = Gezgin Zombi       B = Boss Zombi (Kirmizi)", UI_TEXT),
            ("P = Helikopter Parcasi  F = Yangin   T = Tuzak", UI_TEXT),
        ]
        for i, (line, color) in enumerate(legend):
            surf = self.font_small.render(line, True, color)
            self.screen.blit(surf, (self.width//2 - surf.get_width()//2, 390 + i * 18))

        hint = self.font_small.render(
            "SPACE=AI/Manuel  YON=Manuel Hareket  Q=Cikis", True, UI_DIM)
        self.screen.blit(hint, (self.width//2 - hint.get_width()//2, self.height - 30))

        pygame.display.flip()

    # ── OYUN SONU ────────────────────────
    def draw_game_over(self, result, turn, score=0):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        if result == RESULT_WIN:
            msg, color = "TEBRIKLER!", GREEN
        else:
            msg, color = "OYUN BITTI", RED

        cx = self.width  // 2
        cy = self.height // 2

        for text, col, dy in [
            (msg,                              color,      -50),
            (f"{turn} turda tamamlandi",       WHITE,        0),
            (f"SKOR: {score}",                 YELLOW,      30),
            ("R: Yeniden  M: Menu  Q: Cikis",  LIGHT_GRAY,  65),
        ]:
            surf = self.font_large.render(text, True, col)
            self.screen.blit(surf, (cx - surf.get_width()//2, cy + dy))

        pygame.display.flip()

    def tick(self):
        self.clock.tick(self.fps)

    def quit(self):
        pygame.quit()