import sys, time, tracemalloc
sys.setrecursionlimit(500000)
_FOUND = object()

def ida_star(grid, start, goal, heuristic):
    rows, cols     = len(grid), len(grid[0])
    nodes_expanded = [0]

    def neighbors(r, c):
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                yield (nr, nc)

    def search(path, path_set, g, threshold):
        node = path[-1]
        f    = g + heuristic(node, goal)
        if f > threshold:
            return f, None
        nodes_expanded[0] += 1
        if node == goal:
            return _FOUND, list(path)
        minimum = float('inf')
        for nb in neighbors(*node):
            if nb not in path_set:
                path.append(nb)
                path_set.add(nb)
                t, res = search(path, path_set, g + 1, threshold)
                if t is _FOUND:
                    return _FOUND, res
                if t < minimum:
                    minimum = t
                path.pop()
                path_set.discard(nb)
        return minimum, None

    tracemalloc.start()
    t0        = time.perf_counter()
    threshold = heuristic(start, goal)
    path      = [start]
    path_set  = {start}

    while True:
        t, result = search(path, path_set, 0, threshold)
        if t is _FOUND:
            elapsed = time.perf_counter() - t0
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return {'path': result, 'path_cost': len(result)-1,
                    'nodes_expanded': nodes_expanded[0],
                    'time': elapsed, 'memory_peak': peak, 'found': True}
        if t == float('inf'):
            elapsed = time.perf_counter() - t0
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return {'path': [], 'path_cost': float('inf'),
                    'nodes_expanded': nodes_expanded[0],
                    'time': elapsed, 'memory_peak': peak, 'found': False}
        threshold = t
