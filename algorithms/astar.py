import heapq, time, tracemalloc

def astar(grid, start, goal, heuristic):
    rows, cols = len(grid), len(grid[0])
    tracemalloc.start()
    t0 = time.perf_counter()
    h0        = heuristic(start, goal)
    frontier  = [(h0, 0, 0, start)]
    came_from = {start: None}
    g_score   = {start: 0}
    expanded  = 0
    counter   = 0
    while frontier:
        f, g, _, node = heapq.heappop(frontier)
        if g > g_score.get(node, float('inf')):
            continue
        expanded += 1
        if node == goal:
            elapsed = time.perf_counter() - t0
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            return _result(_reconstruct(came_from, goal), g, expanded, elapsed, peak, True)
        r, c = node
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            nb = (nr, nc)
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
                ng = g + 1
                if ng < g_score.get(nb, float('inf')):
                    g_score[nb]   = ng
                    came_from[nb] = node
                    counter += 1
                    heapq.heappush(frontier, (ng + heuristic(nb, goal), ng, counter, nb))
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return _result([], float('inf'), expanded, elapsed, peak, False)

def _reconstruct(came_from, node):
    path = []
    while node is not None:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path

def _result(path, cost, expanded, elapsed, peak, found):
    return {'path': path, 'path_cost': cost, 'nodes_expanded': expanded,
            'time': elapsed, 'memory_peak': peak, 'found': found}
