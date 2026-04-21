# A* Search Algorithm Comparison
**CS5100 — Foundations of Artificial Intelligence | Spring 2026**
**Northeastern University | Bhavesh Kulkarni**

## Paper
Hart, P., Nilsson, N., & Raphael, B. (1968). A Formal Basis for the Heuristic Determination of Minimum Cost Paths. *IEEE Transactions on Systems Science and Cybernetics.*

## Overview
This project reproduces and extends the foundational A* paper by implementing five search algorithms and comparing them across 13 environments on five metrics.

## Algorithms
- Uniform Cost Search (UCS) — uninformed baseline
- A* with admissible heuristic (Manhattan distance)
- A* with inadmissible heuristic (inflated Manhattan ×2)
- Weighted A* with w ∈ {1.0, 1.5, 2.0, 3.0}
- Iterative Deepening A* (IDA*)

## Environments
- Grid worlds: 10×10, 20×20, 50×50 at 10%, 20%, 30% obstacle density
- Perfect mazes: 10×10, 20×20
- Pacman layouts: smallMaze, mediumMaze

## Metrics
- Nodes expanded
- Path cost
- Execution time (ms)
- Memory usage (KB)
- Suboptimality ratio (wA* only)

## Setup
```bash
pip install -r requirements.txt
```

## Usage
```bash
# Quick run (small environments)
python main.py --quick

# Full run (all 13 environments)
python main.py

# Full run with path visualizations
python main.py --visualize
```

## Results
All results are saved to `results/`:
- `summary.csv` — all metrics
- `nodes_<env>.png` — nodes expanded per environment
- `memory_astar_vs_ida.png` — memory comparison
- `wa_suboptimality.png` — wA* trade-off curves
- `time_comparison.png` — execution time
- `path_cost.png` — path cost comparison
- `density_effect.png` — obstacle density effect

## Project Structure
cat > .gitignore << 'EOF'
.venv/
__pycache__/
*.pyc
.DS_Store
