import argparse, csv, os
from experiments import run_all
from visualize   import generate_all, chart_path
from algorithms  import astar
from heuristics  import manhattan

def print_summary(results):
    H = (f"{'Algorithm':<25} {'Environment':<28} "
         f"{'Found':>5} {'Nodes':>8} {'Cost':>6} {'ms':>8} {'KB':>7} {'SubOpt':>7}")
    SEP = "=" * len(H)
    print(f"\n{SEP}\nMILESTONE 2 — RESULTS SUMMARY\n{SEP}\n{H}\n{'-'*len(H)}")
    for r in results:
        if r.get('skipped'):
            print(f"  {'IDA*':<23} {r['env_name']:<28}  SKIPPED")
            continue
        f = "YES" if r['found'] else "NO"
        n = str(r['nodes_expanded'])      if r['nodes_expanded']  else "-"
        c = str(r['path_cost'])           if r['path_cost']       else "-"
        t = f"{r['time']*1000:.1f}"       if r['time']            else "-"
        m = f"{r['memory_peak_kb']:.1f}"  if r['memory_peak_kb']  else "-"
        s = f"{r['suboptimality']:.3f}"   if r['suboptimality']   else "-"
        print(f"  {r['algorithm']:<23} {r['env_name']:<28}"
              f" {f:>5} {n:>8} {c:>6} {t:>8} {m:>7} {s:>7}")
    print(SEP)
    _check(results)

def _check(results):
    print("\n── Success Criteria Check ──")
    passed_a = True
    for env in dict.fromkeys(r['env_name'] for r in results):
        u = next((r for r in results if r['env_name']==env and r['algorithm']=='UCS' and r['nodes_expanded']), None)
        a = next((r for r in results if r['env_name']==env and r['algorithm']=='A* (admissible)' and r['nodes_expanded']), None)
        if u and a and a['nodes_expanded'] >= u['nodes_expanded']:
            print(f"  [FAIL] (a) A* nodes >= UCS on {env}"); passed_a = False
    if passed_a: print("  [PASS] (a) A* expands fewer nodes than UCS on all environments")

    passed_b = True
    for env in dict.fromkeys(r['env_name'] for r in results):
        u = next((r for r in results if r['env_name']==env and r['algorithm']=='UCS' and r.get('path_cost')), None)
        a = next((r for r in results if r['env_name']==env and r['algorithm']=='A* (admissible)' and r.get('path_cost')), None)
        if u and a and a['path_cost'] != u['path_cost']:
            print(f"  [FAIL] (b) A* not optimal on {env}"); passed_b = False
    if passed_b: print("  [PASS] (b) A* (admissible) always returns optimal path")

    passed_c = True
    for env in dict.fromkeys(r['env_name'] for r in results):
        ratios = []
        for w in [1.0, 1.5, 2.0, 3.0]:
            m = next((r for r in results if r['env_name']==env
                      and r['algorithm']==f"wA* w={w}" and r.get('suboptimality')), None)
            ratios.append(m['suboptimality'] if m else None)
        valid = [v for v in ratios if v is not None]
        if len(valid) > 1 and valid != sorted(valid):
            print(f"  [WARN] (c) wA* not monotone on {env}"); passed_c = False
    if passed_c: print("  [PASS] (c) wA* suboptimality increases with w")

    passed_d = True
    for env in dict.fromkeys(r['env_name'] for r in results):
        i = next((r for r in results if r['env_name']==env and r['algorithm']=='IDA*'
                  and not r.get('skipped') and r.get('memory_peak_kb')), None)
        a = next((r for r in results if r['env_name']==env and r['algorithm']=='A* (admissible)'
                  and r.get('memory_peak_kb')), None)
        if i and a and i['memory_peak_kb'] >= a['memory_peak_kb']:
            print(f"  [NOTE] (d) IDA* mem >= A* on {env} (expected on small grids)"); passed_d = False
    if passed_d: print("  [PASS] (d) IDA* uses less memory than A*")
    print()

def save_csv(results):
    os.makedirs("results", exist_ok=True)
    fields = ['algorithm','env_name','found','nodes_expanded',
              'path_cost','time','memory_peak_kb','weight','suboptimality']
    with open("results/summary.csv","w",newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader(); w.writerows(results)
    print("[CSV] Saved -> results/summary.csv")

def draw_paths():
    from environments import make_grid, get_pacman_layout
    from environments.maze import make_maze_iterative
    for fn, args in [
        (make_grid,           (10, 0.20, 42)),
        (make_grid,           (20, 0.20, 42)),
        (make_maze_iterative, (10, 10)),
        (get_pacman_layout,   ('smallMaze',)),
    ]:
        grid, start, goal, name = fn(*args)
        r = astar(grid, start, goal, manhattan)
        if r['found']:
            out = chart_path(grid, r['path'], start, goal, name)
            print(f"  Saved: {out}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick',     action='store_true')
    ap.add_argument('--visualize', action='store_true')
    ap.add_argument('--no-charts', action='store_true')
    args = ap.parse_args()

    print("="*55)
    print("  FAI Capstone — Milestone 2")
    print("  A* Search Algorithm Comparison")
    print("  CS5100 · Spring 2026 · Bhavesh Kulkarni")
    print("="*55)

    if args.quick:
        import experiments as em
        from environments import make_grid, get_pacman_layout
        from environments.maze import make_maze_iterative
        em.build_environments = lambda: [
            make_grid(10, 0.10, 42),
            make_grid(10, 0.20, 42),
            make_grid(10, 0.30, 42),
            make_maze_iterative(10, 10, seed=7),
            get_pacman_layout('smallMaze'),
        ]
        print("[Mode] Quick — small environments only\n")

    results = run_all(verbose=True)
    print_summary(results)
    save_csv(results)
    if not args.no_charts:
        generate_all(results)
    if args.visualize:
        print("\n[Paths] Drawing A* paths...")
        draw_paths()
    print("\nDone. Check results/ for all charts and summary.csv\n")

if __name__ == '__main__':
    main()
