# ─────────────────────────────────────────
#  greedy.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

import heapq


def _heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def greedy_next_move(game_map, zombie_pos, target_pos):
    """
    Greedy Best First Search — WandererZombie için.

    Maliyet hesabı yapmaz; yalnızca Manhattan mesafesini
    sezgisel olarak kullanarak hedefe doğru ilerler.

    Returns:
        (r, c) — bir sonraki adım; yol bulunamazsa mevcut konum
    """
    start = zombie_pos
    goal  = target_pos

    open_heap = []
    heapq.heappush(open_heap, (_heuristic(start, goal), start))

    came_from = {}
    visited   = {start}

    while open_heap:
        _, current = heapq.heappop(open_heap)

        if current == goal:
            return _first_step(came_from, start, goal)

        for neighbor in game_map.neighbors(*current):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                heapq.heappush(open_heap, (_heuristic(neighbor, goal), neighbor))

    return zombie_pos


def _first_step(came_from, start, goal):
    """came_from zincirinden başlangıca en yakın ilk adımı döndürür."""
    current = goal
    while came_from.get(current) != start:
        current = came_from.get(current)
        if current is None:
            return start
    return current
