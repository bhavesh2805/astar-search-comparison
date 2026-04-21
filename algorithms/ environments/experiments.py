# experiments.py
# Runs every algorithm × every environment and collects all metrics.

import time
from environments import make_grid, make_maze_iterative, get_pacman_layout
from algorithms import ucs, astar, weighted_astar, ida_star
from heuristics import manhattan, inflated_manhattan

WEIGHTS = [1.0, 1.5, 2.0, 3.0]
IDA_MAX_CELLS = 25 * 25   # skip IDA* on grids larger than this


def build_environments():
    envs = []
    # Grid worlds: 3 sizes × 3 densities
    for size in [10, 20, 50]:
        for density in [0.10, 0.20, 0.30]:
            envs.append(make_grid(size, density, seed=42))
    # Mazes
    for dim in [10, 20]:
        envs.append(make_maze_iterative(dim, dim, seed=7))
    # Pacman
    for layout in ['smallMaze', 'mediumMaze']:
        envs.append(get_pacman_layout(layout))
    return envs


def run_all(verbose=True):
    envs    = build_environments()
    results = []
    inflated_h = inflated_manhattan(factor=2.0)

    for grid, start, goal, env_name in envs:
        cells = len(grid) * len(grid[0])
        if verbose:
            print(f"\n{'='*58}")
            print(f"  {env_name}  ({len(grid)}×{len(grid[0])}, {cells} cells)")
            print(f"{'='*58}")

        # 1. UCS
        r = ucs(grid, start, goal)
        _log(r, "UCS", verbose)
        results.append(_pack(r, "UCS", env_name))

        # 2. A* admissible
        r = astar(grid, start, goal, manhattan)
        _log(r, "A* (admissible)", verbose)
        results.append(_pack(r, "A* (admissible)", env_name))
        optimal_cost = r['path_cost'] if r['found'] else float('inf')

        # 3. A* inadmissible (inflated ×2)
        r = astar(grid, start, goal, inflated_h)
        _log(r, "A* (inadmissible x2)", verbose)
        results.append(_pack(r, "A* (inadmissible x2)", env_name))

        # 4. Weighted A*
        for w in WEIGHTS:
            r = weighted_astar(grid, start, goal, manhattan, weight=w)
            subopt = round(r['path_cost'] / optimal_cost, 4) \
                     if r['found'] and optimal_cost < float('inf') else None
            r['suboptimality'] = subopt
            label = f"wA* w={w}"
            _log(r, label, verbose)
            results.append(_pack(r, label, env_name, weight=w, suboptimality=subopt))

        # 5. IDA* (skip large grids)
        if cells <= IDA_MAX_CELLS:
            r = ida_star(grid, start, goal, manhattan)
            _log(r, "IDA*", verbose)
            results.append(_pack(r, "IDA*", env_name))
        else:
            if verbose:
                print(f"  IDA* SKIPPED (grid too large: {cells} cells)")
            results.append({
                'env_name': env_name, 'algorithm': 'IDA*',
                'nodes_expanded': None, 'path_cost': None,
                'time': None, 'memory_peak_kb': None,
                'found': None, 'weight': None,
                'suboptimality': None, 'skipped': True
            })

    return results


def _log(r, label, verbose):
    if not verbose:
        return
    s = "FOUND" if r['found'] else "NOT FOUND"
    c = r['path_cost'] if r['found'] else "—"
    print(f"  [{label:<23}] {s}  "
          f"nodes={r['nodes_expanded']:6d}  cost={str(c):<5}  "
          f"time={r['time']*1000:7.2f}ms  "
          f"mem={r['memory_peak']/1024:.1f}KB")


def _pack(r, algorithm, env_name, weight=None, suboptimality=None):
    return {
        'env_name':        env_name,
        'algorithm':       algorithm,
        'nodes_expanded':  r['nodes_expanded'],
        'path_cost':       r['path_cost'] if r['found'] else None,
        'time':            r['time'],
        'memory_peak_kb':  r['memory_peak'] / 1024,
        'found':           r['found'],
        'weight':          weight,
        'suboptimality':   suboptimality,
        'skipped':         False
    }