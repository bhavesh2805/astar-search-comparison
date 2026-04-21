#!/usr/bin/env python3
# main.py — Entry point
# Usage:
#   python main.py              # full run
#   python main.py --quick      # small envs only
#   python main.py --visualize  # also draw paths

import argparse, csv, os
from experiments import run_all, build_environments
from visualize import generate_all_charts, plot_path
from algorithms import astar
from heuristics import manhattan


def print_table(results):
    hdr = f"{'Algorithm':<25} {'Environment':<28} {'Found':>5} " \
          f"{'Nodes':>8} {'Cost':>6} {'ms':>8} {'KB':>7} {'SubOpt':>7}"
    sep = "=" * len(hdr)
    print(f"\n{sep}\nRESULTS SUMMARY\n{sep}\n{hdr}\n{'-'*len(hdr)}")
    for r in results:
        if r.get('skipped'):
            print(f"  {'IDA*':<23} {r['env_name']:<28}  SKIPPED"); continue
        f  = "YES" if r['found'] else "NO"
        n  = str(r['nodes_expanded'])  if r['nodes_expanded']  else "—"
        c  = str(r['path_cost'])       if r['path_cost']       else "—"
        t  = f"{r['time']*1000:.1f}"  if r['time']            else "—"
        m  = f"{r['memory_peak_kb']:.1f}" if r['memory_peak_kb'] else "—"
        s  = f"{r['suboptimality']:.3f}"  if r['suboptimality']  else "—"
        print(f"  {r['algorithm']:<23} {r['env_name']:<28} "
              f"{f:>5} {n:>8} {c:>6} {t:>8} {m:>7} {s:>7}")
    print(sep)


def save_csv(results):
    os.makedirs("results", exist_ok=True)
    fields = ['algorithm','env_name','found','nodes_expanded',
              'path_cost','time','memory_peak_kb','weight','suboptimality']
    with open("results/summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader(); w.writerows(results)
    print("\n[CSV] Saved to results/summary.csv")


def path_visualizations():
    from environments import make_grid, get_pacman_layout
    from environments.maze import make_maze_iterative
    for fn, args in [
        (make_grid,            (10, 0.20, 42)),
        (make_grid,            (20, 0.20, 42)),
        (make_maze_iterative,  (10, 10)),
        (get_pacman_layout,    ('smallMaze',)),
    ]:
        grid, start, goal, name = fn(*args)
        r = astar(grid, start, goal, manhattan)
        if r['found']:
            p = plot_path(grid, r['path'], start, goal, name)
            print(f"  Saved: {p}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick',     action='store_true')
    ap.add_argument('--visualize', action='store_true')
    ap.add_argument('--no-charts', action='store_true')
    args = ap.parse_args()

    print("="*55)
    print("  FAI Capstone — A* Search Algorithm Comparison")
    print("  CS5100 · Spring 2026 · Bhavesh Kulkarni")
    print("="*55)

    if args.quick:
        import experiments as em
        from environments import make_grid, get_pacman_layout
        from environments.maze import make_maze_iterative
        em.build_environments = lambda: [
            make_grid(10, 0.10, 42), make_grid(10, 0.20, 42),
            make_grid(10, 0.30, 42), make_maze_iterative(10,10,seed=7),
            get_pacman_layout('smallMaze')
        ]

    results = run_all(verbose=True)
    print_table(results)
    save_csv(results)

    if not args.no_charts:
        generate_all_charts(results)

    if args.visualize:
        print("\n[Paths] Drawing A* paths...")
        path_visualizations()

    print("\n✓ Done. Check results/ for all charts and summary.csv\n")


if __name__ == '__main__':
    main()