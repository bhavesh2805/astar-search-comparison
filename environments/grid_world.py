import random
from collections import deque

def make_grid(size, obstacle_density=0.2, seed=None):
    rng   = random.Random(seed)
    start = (0, 0)
    goal  = (size - 1, size - 1)
    for _ in range(200):
        grid = [[0] * size for _ in range(size)]
        for r in range(size):
            for c in range(size):
                if (r, c) in (start, goal):
                    continue
                if rng.random() < obstacle_density:
                    grid[r][c] = 1
        if _path_exists(grid, start, goal, size):
            return grid, start, goal, f"grid_{size}x{size}_d{int(obstacle_density*100)}"
    for c in range(size):
        grid[0][c] = 0
    for r in range(size):
        grid[r][size-1] = 0
    return grid, start, goal, f"grid_{size}x{size}_d{int(obstacle_density*100)}"

def _path_exists(grid, start, goal, size):
    visited = {start}
    q = deque([start])
    while q:
        r, c = q.popleft()
        if (r, c) == goal:
            return True
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == 0 and (nr,nc) not in visited:
                visited.add((nr, nc))
                q.append((nr, nc))
    return False
