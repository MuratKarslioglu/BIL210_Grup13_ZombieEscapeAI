# ─────────────────────────────────────────
#  constants.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

# ── EKRAN ────────────────────────────────
TILE_SIZE    = 36
UI_HEIGHT    = 120
FPS_DEFAULT  = 5
FPS_MIN      = 1
FPS_MAX      = 15

# ── HARİTA ───────────────────────────────
GRID_SMALL   = 15
GRID_LARGE   = 20

# ── HÜCRE TİPLERİ ────────────────────────
EMPTY        = 0
OBSTACLE     = 1
FIRE         = 2
TRAP         = 3
PART         = 4
HELICOPTER   = 5
AGENT        = 6
WANDERER     = 7
BOSS         = 8

# ── MALİYETLER ───────────────────────────
COST = {
    EMPTY:      1,
    FIRE:       6,
    TRAP:       10,
    WANDERER:   20,
    BOSS:       20,
    OBSTACLE:   float('inf'),
}

# ── ZORLUK AYARLARI ──────────────────────
DIFFICULTY = {
    "easy": {
        "grid":               GRID_SMALL,
        "parts":              3,
        "wanderer_zombies":   3,
        "boss_zombies":       0,
        "lives":              7,
        "fire_tiles":         5,
        "trap_tiles":         3,
        "boss_chase_range":    0,
        "wanderer_detect":     3,
        "agent_move_interval": 2,
        "boss_move_interval":  2,
    },
    "medium": {
        "grid":               GRID_LARGE,
        "parts":              5,
        "wanderer_zombies":   4,
        "boss_zombies":       1,
        "lives":              7,
        "fire_tiles":         10,
        "trap_tiles":         6,
        "boss_chase_range":   8,
        "wanderer_detect":    4,
        "agent_move_interval": 2,
        "boss_move_interval":  2,
    },
    "hard": {
        "grid":               GRID_LARGE,
        "parts":              7,
        "wanderer_zombies":   5,
        "boss_zombies":       2,
        "lives":              5,
        "fire_tiles":         15,
        "trap_tiles":         10,
        "boss_chase_range":   5,
        "wanderer_detect":    4,
        "agent_move_interval": 2,
        "boss_move_interval":  3,
    },
}

# ── RENKLER ──────────────────────────────
BLACK        = (  0,   0,   0)
WHITE        = (255, 255, 255)
DARK_GRAY    = ( 16,  16,  22)   # Hücre arkaplanı
GRAY         = ( 42,  42,  54)   # Grid çizgileri
LIGHT_GRAY   = (155, 157, 172)   # Soluk metin

GREEN        = ( 40, 215,  85)   # Ajan        — parlak zümrüt
YELLOW_GREEN = (125, 200,  20)   # Gezgin zombi — toksik limon
DARK_RED     = (205,  28,  28)   # Boss zombi   — kan kırmızısı
BLUE         = ( 25, 120, 240)   # Helikopter   — elektrik mavisi
YELLOW       = (200, 170,  22)   # A* yolu      — altın
ORANGE       = (235,  52,   8)   # Yangın       — kızıl turuncu
PURPLE       = (118,  32, 172)   # Tuzak        — derin mor
CYAN         = (  8, 192, 170)   # Parça        — turkuaz
BROWN        = ( 50,  40,  32)   # Engel        — koyu arduvaz
RED          = (222,  45,  45)   # Can / hata

# ── UI ───────────────────────────────────
UI_BG        = (  8,   8,  14)
UI_TEXT      = (185, 188, 202)
UI_ACCENT    = ( 40, 215,  85)   # Ajan rengiyle eşleşir
UI_DIM       = ( 76,  78,  92)

# ── DİNAMİK ORTAM ────────────────────────
REPLAN_INTERVAL    = 5
FIRE_SPREAD_CHANCE = 0.08   # 0.2'den düşürüldü — daha yavaş yayılım

# ── OYUN SONUÇLARI ───────────────────────
RESULT_WIN   = "win"
RESULT_LOSE  = "lose"
RESULT_PLAY  = "playing"
