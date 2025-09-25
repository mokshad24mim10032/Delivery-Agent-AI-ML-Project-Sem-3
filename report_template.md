# CSA2001 Project Report Template

## 1. Environment model (0.5 page)
- Grid description (integer movement costs >=1). Static obstacles (#), moving obstacles description.
- Agent actions (4-connected movements), assumptions (deterministic schedule vs unpredictable), cost model.

## 2. Agent design (1 page)
- Representation of states, actions, transition model.
- Planner selection rationale.

## 3. Heuristics used (0.5 page)
- Manhattan distance as admissible heuristic (proof sketch).

## 4. Implementation details (1 page)
- Files, CLI usage, reproducibility (random seeds).
- Dynamic replanning approach: when obstacle appears, run A*; fallback to local search (Simulated Annealing).

## 5. Experiments & results (1.5 pages)
- Table: For each map and planner: path cost, nodes expanded, runtime.
- Short plots: cost vs map size, nodes expanded vs planner.

## 6. Analysis & conclusion (1 page)
- When A* beats UCS/BFS, where local search helps, limitations.

## 7. Appendix
- Map formats, sample logs, instructions to run demo.
