# ─────────────────────────────────────────
#  astar.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

import heapq
from constants import COST, FIRE


def heuristic(a, b):
    """Manhattan Distance"""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# Uzaklığa göre kademeli ceza — çok yüksek değerler ajanı köşeye sıkıştırır
_ZOMBIE_DETECT_RANGE = 5
_ZOMBIE_FLEE_COSTS   = [0, 18, 10, 5, 2, 1]  # index = Manhattan mesafesi


def astar(game_map, start, goal, zombie_positions=None, blocked_positions=None,
          boss_positions=None):
    """
    A* algoritması.

    zombie_positions : set[(r,c)] — kademeli kaçınma cezası uygulanan zombi konumları
    blocked_positions: set[(r,c)] — tamamen atlanacak hücreler (boss için diğer zombiler)
    """
    if zombie_positions is None:
        zombie_positions = set()
    if blocked_positions is None:
        blocked_positions = set()
    if boss_positions is None:
        boss_positions = set()

    h0        = heuristic(start, goal)
    open_heap = []
    heapq.heappush(open_heap, (h0, 0, start))

    came_from = {}
    g_score   = {start: 0}

    while open_heap:
        _, g, current = heapq.heappop(open_heap)

        if current == goal:
            return _reconstruct(came_from, current)

        if g > g_score.get(current, float('inf')):
            continue

        for nr, nc in game_map.neighbors(*current):
            neighbor = (nr, nc)

            # Boss'un diğer zombiler üzerinden geçmesini engelle
            if neighbor in blocked_positions:
                continue

            base_cost = game_map.cell_cost(nr, nc)

            # Zombi uzaklık cezası — en yakın gezgine göre kademeli
            zombie_penalty = 0
            for zpos in zombie_positions:
                d = abs(nr - zpos[0]) + abs(nc - zpos[1])
                if d <= _ZOMBIE_DETECT_RANGE:
                    p = _ZOMBIE_FLEE_COSTS[d]
                    if p > zombie_penalty:
                        zombie_penalty = p

            # Boss cezası — 3× daha yüksek (A* ile takip eder, çok tehlikeli)
            for bpos in boss_positions:
                d = abs(nr - bpos[0]) + abs(nc - bpos[1])
                if d <= _ZOMBIE_DETECT_RANGE:
                    p = _ZOMBIE_FLEE_COSTS[d] * 3
                    if p > zombie_penalty:
                        zombie_penalty = p

            # Yangın yayılma riski — komşu hücrelerde ateş varsa ekstra maliyet
            fire_penalty = 0
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                ar, ac = nr + dr, nc + dc
                if game_map.in_bounds(ar, ac) and game_map.get(ar, ac) == FIRE:
                    fire_penalty = COST[FIRE] // 2
                    break

            tentative_g = g + base_cost + zombie_penalty + fire_penalty

            if tentative_g < g_score.get(neighbor, float('inf')):
                g_score[neighbor]   = tentative_g
                came_from[neighbor] = current
                h = heuristic(neighbor, goal)
                heapq.heappush(open_heap, (tentative_g + h, tentative_g, neighbor))

    return []


def _reconstruct(came_from, current):
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path