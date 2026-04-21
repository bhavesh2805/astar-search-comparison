import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

OUT = "results"
os.makedirs(OUT, exist_ok=True)

COLORS = {
    'UCS':                  '#e74c3c',
    'A* (admissible)':      '#2ecc71',
    'A* (inadmissible x2)': '#f39c12',
    'wA* w=1.0':            '#3498db',
    'wA* w=1.5':            '#9b59b6',
    'wA* w=2.0':            '#1abc9c',
    'wA* w=3.0':            '#e67e22',
    'IDA*':                 '#34495e',
}
ALGO_ORDER = ['UCS','A* (admissible)','A* (inadmissible x2)',
              'wA* w=1.0','wA* w=1.5','wA* w=2.0','wA* w=3.0','IDA*']

def _get(results, env=None, algo=None):
    out = [r for r in results if not r.get('skipped') and r['nodes_expanded'] is not None]
    if env:  out = [r for r in out if r['env_name']  == env]
    if algo: out = [r for r in out if r['algorithm'] == algo]
    return out

def chart_nodes_per_env(results):
    saved = []
    envs  = list(dict.fromkeys(r['env_name'] for r in results))
    for env in envs:
        data  = _get(results, env=env)
        if not data: continue
        amap  = {r['algorithm']: r['nodes_expanded'] for r in data}
        algos = [a for a in ALGO_ORDER if a in amap]
        vals  = [amap[a] for a in algos]
        x     = np.arange(len(algos))
        fig, ax = plt.subplots(figsize=(11, 4))
        bars = ax.bar(x, vals, 0.65, color=[COLORS.get(a,'#bbb') for a in algos],
                      edgecolor='black', linewidth=0.5)
        ax.set_xticks(x)
        ax.set_xticklabels(algos, rotation=25, ha='right', fontsize=8)
        ax.set_ylabel("Nodes Expanded")
        ax.set_title(f"Nodes Expanded — {env}", fontweight='bold')
        ax.yaxis.grid(True, linestyle='--', alpha=0.6)
        ax.set_axisbelow(True)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+max(vals)*0.01,
                    str(int(v)), ha='center', va='bottom', fontsize=7)
        fig.tight_layout()
        path = f"{OUT}/nodes_{env}.png"
        fig.savefig(path, dpi=120); plt.close(fig); saved.append(path)
    return saved

def chart_memory(results):
    algos = ['A* (admissible)', 'IDA*']
    envs  = [e for e in dict.fromkeys(r['env_name'] for r in results)
             if any(r['algorithm']=='IDA*' and not r.get('skipped')
                    and r.get('memory_peak_kb') for r in results if r['env_name']==e)]
    if not envs: return []
    x, w = np.arange(len(envs)), 0.35
    fig, ax = plt.subplots(figsize=(14, 5))
    for i, algo in enumerate(algos):
        vals = []
        for env in envs:
            m = [r for r in results if r['env_name']==env and r['algorithm']==algo
                 and not r.get('skipped') and r.get('memory_peak_kb')]
            vals.append(m[0]['memory_peak_kb'] if m else 0)
        ax.bar(x+i*w, vals, w, label=algo, color=COLORS.get(algo,'#aaa'),
               edgecolor='black', linewidth=0.5)
    ax.set_xticks(x+w/2)
    ax.set_xticklabels(envs, rotation=30, ha='right', fontsize=8)
    ax.set_ylabel("Peak Memory (KB)")
    ax.set_title("Memory Usage: A* vs IDA*", fontweight='bold')
    ax.legend(); ax.yaxis.grid(True, linestyle='--', alpha=0.6); ax.set_axisbelow(True)
    fig.tight_layout()
    path = f"{OUT}/memory_astar_vs_ida.png"
    fig.savefig(path, dpi=120); plt.close(fig)
    return [path]

def chart_wa_tradeoff(results):
    weights = [1.0, 1.5, 2.0, 3.0]
    envs    = list(dict.fromkeys(r['env_name'] for r in results))
    ncols   = min(3, len(envs))
    nrows   = -(-len(envs) // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(5*ncols, 4*nrows))
    axes = np.array(axes).flatten()
    for ax, env in zip(axes, envs):
        ratios, nodes = [], []
        for w in weights:
            lbl = f"wA* w={w}"
            m   = [r for r in results if r['env_name']==env
                   and r['algorithm']==lbl and not r.get('skipped')]
            ratios.append(m[0]['suboptimality']  if m and m[0].get('suboptimality')  else None)
            nodes.append(m[0]['nodes_expanded']  if m and m[0].get('nodes_expanded') else None)
        ax2 = ax.twinx()
        vr  = [(w,v) for w,v in zip(weights,ratios) if v is not None]
        vn  = [(w,v) for w,v in zip(weights,nodes)  if v is not None]
        if vr:
            ws, vs = zip(*vr)
            ax.plot(ws, vs, 'o-', color='#e74c3c', label='Subopt ratio')
            ax.axhline(1.0, color='gray', ls='--', lw=0.8)
            ax.set_ylabel("Suboptimality Ratio", color='#e74c3c', fontsize=8)
            ax.tick_params(axis='y', labelcolor='#e74c3c')
        if vn:
            ws, vs = zip(*vn)
            ax2.plot(ws, vs, 's--', color='#2980b9', label='Nodes')
            ax2.set_ylabel("Nodes Expanded", color='#2980b9', fontsize=8)
            ax2.tick_params(axis='y', labelcolor='#2980b9')
        ax.set_xlabel("Weight (w)"); ax.set_xticks(weights)
        ax.set_title(env, fontsize=8, fontweight='bold')
        ax.grid(True, linestyle='--', alpha=0.4)
    for ax in axes[len(envs):]: ax.set_visible(False)
    fig.suptitle("wA* Trade-off: Suboptimality Ratio vs Weight", fontsize=12, fontweight='bold')
    fig.tight_layout(rect=[0,0,1,0.95])
    path = f"{OUT}/wa_suboptimality.png"
    fig.savefig(path, dpi=120); plt.close(fig)
    return [path]

def chart_time(results):
    algos = ['UCS','A* (admissible)','IDA*']
    envs  = list(dict.fromkeys(r['env_name'] for r in results))
    x, w  = np.arange(len(envs)), 0.25
    fig, ax = plt.subplots(figsize=(16, 5))
    for i, algo in enumerate(algos):
        vals = []
        for env in envs:
            m = [r for r in results if r['env_name']==env and r['algorithm']==algo
                 and not r.get('skipped') and r.get('time') is not None]
            vals.append(m[0]['time']*1000 if m else 0)
        ax.bar(x+i*w, vals, w, label=algo, color=COLORS.get(algo,'#aaa'),
               edgecolor='black', linewidth=0.5)
    ax.set_xticks(x+w)
    ax.set_xticklabels(envs, rotation=35, ha='right', fontsize=8)
    ax.set_ylabel("Time (ms)")
    ax.set_title("Execution Time: UCS vs A* vs IDA*", fontweight='bold')
    ax.legend(); ax.yaxis.grid(True, linestyle='--', alpha=0.6); ax.set_axisbelow(True)
    fig.tight_layout()
    path = f"{OUT}/time_comparison.png"
    fig.savefig(path, dpi=120); plt.close(fig)
    return [path]

def chart_path_cost(results):
    algos = ['UCS','A* (admissible)','A* (inadmissible x2)','wA* w=3.0']
    envs  = list(dict.fromkeys(r['env_name'] for r in results))
    x, w  = np.arange(len(envs)), 0.2
    fig, ax = plt.subplots(figsize=(16, 5))
    for i, algo in enumerate(algos):
        vals = []
        for env in envs:
            m = [r for r in results if r['env_name']==env and r['algorithm']==algo
                 and not r.get('skipped') and r.get('path_cost') is not None]
            vals.append(m[0]['path_cost'] if m else 0)
        ax.bar(x+i*w, vals, w, label=algo, color=COLORS.get(algo,'#aaa'),
               edgecolor='black', linewidth=0.5)
    ax.set_xticks(x+w*1.5)
    ax.set_xticklabels(envs, rotation=35, ha='right', fontsize=8)
    ax.set_ylabel("Path Cost (steps)")
    ax.set_title("Path Cost: Admissible vs Inadmissible Heuristics", fontweight='bold')
    ax.legend(); ax.yaxis.grid(True, linestyle='--', alpha=0.6); ax.set_axisbelow(True)
    fig.tight_layout()
    path = f"{OUT}/path_cost.png"
    fig.savefig(path, dpi=120); plt.close(fig)
    return [path]

def chart_density_effect(results):
    sizes = [10, 20, 50]
    dens  = [10, 20, 30]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for ax, sz in zip(axes, sizes):
        for algo in ['UCS','A* (admissible)']:
            vals = []
            for d in dens:
                env = f"grid_{sz}x{sz}_d{d}"
                m   = [r for r in results if r['env_name']==env and r['algorithm']==algo
                       and not r.get('skipped') and r.get('nodes_expanded') is not None]
                vals.append(m[0]['nodes_expanded'] if m else 0)
            ax.plot(dens, vals, 'o-', label=algo, color=COLORS.get(algo))
        ax.set_title(f"Grid {sz}x{sz}", fontweight='bold')
        ax.set_xlabel("Obstacle Density (%)")
        ax.set_ylabel("Nodes Expanded")
        ax.set_xticks(dens); ax.legend(fontsize=8)
        ax.grid(True, linestyle='--', alpha=0.5)
    fig.suptitle("Effect of Obstacle Density on Nodes Expanded", fontsize=13, fontweight='bold')
    fig.tight_layout(rect=[0,0,1,0.93])
    path = f"{OUT}/density_effect.png"
    fig.savefig(path, dpi=120); plt.close(fig)
    return [path]

def chart_path(grid, path, start, goal, env_name):
    rows, cols = len(grid), len(grid[0])
    img = np.ones((rows, cols, 3))
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                img[r][c] = [0.15, 0.15, 0.15]
    for r, c in path:
        img[r][c] = [0.2, 0.6, 1.0]
    sr, sc = start; gr, gc = goal
    img[sr][sc] = [0.0, 0.85, 0.0]
    img[gr][gc] = [0.9, 0.1,  0.1]
    fig, ax = plt.subplots(figsize=(max(6,cols//3), max(6,rows//3)))
    ax.imshow(img, interpolation='nearest')
    ax.set_title(f"A* Path — {env_name}  (len={len(path)-1})", fontweight='bold')
    ax.axis('off')
    patches = [
        mpatches.Patch(color=(0,.85,0),     label='Start'),
        mpatches.Patch(color=(.9,.1,.1),    label='Goal'),
        mpatches.Patch(color=(.2,.6,1.),    label='Path'),
        mpatches.Patch(color=(.15,.15,.15), label='Wall'),
    ]
    ax.legend(handles=patches, loc='upper right', fontsize=8)
    fig.tight_layout()
    path_out = f"{OUT}/path_{env_name}.png"
    fig.savefig(path_out, dpi=120, bbox_inches='tight'); plt.close(fig)
    return path_out

def generate_all(results):
    saved = []
    print("\n[Charts] Generating all charts...")
    saved += chart_nodes_per_env(results)
    saved += chart_memory(results)
    saved += chart_wa_tradeoff(results)
    saved += chart_time(results)
    saved += chart_path_cost(results)
    saved += chart_density_effect(results)
    print(f"[Charts] {len(saved)} chart(s) saved to '{OUT}/'")
    return saved
