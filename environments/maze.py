import random

def make_maze_iterative(rows=10, cols=10, seed=None):
    rng  = random.Random(seed)
    h    = 2 * rows + 1
    w    = 2 * cols + 1
    grid = [[1] * w for _ in range(h)]

    def to_phys(r, c):
        return (2*r+1, 2*c+1)

    stack   = [(0, 0)]
    visited = {(0, 0)}
    gr, gc  = to_phys(0, 0)
    grid[gr][gc] = 0

    while stack:
        r, c   = stack[-1]
        gr, gc = to_phys(r, c)
        dirs   = [(0,1),(0,-1),(1,0),(-1,0)]
        rng.shuffle(dirs)
        moved  = False
        for dr, dc in dirs:
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr,nc) not in visited:
                visited.add((nr, nc))
                grid[gr+dr][gc+dc] = 0
                ngr, ngc = to_phys(nr, nc)
                grid[ngr][ngc] = 0
                stack.append((nr, nc))
                moved = True
                break
        if not moved:
            stack.pop()

    start = to_phys(0, 0)
    goal  = to_phys(rows-1, cols-1)
    return grid, start, goal, f"maze_{rows}x{cols}"
