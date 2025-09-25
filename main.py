#!/usr/bin/env python3
import argparse
import time
import os
import csv
from grid import Grid
from planners import bfs, uniform_cost_search, astar, simulated_annealing_replan
from utils import visualize_path, ensure_dir, log_result


def run_planner(planner_name, grid, start, goal, visualize=False):
    start_time = time.time()
    if planner_name == 'bfs':
        path, nodes_expanded = bfs(grid, start, goal)
    elif planner_name == 'ucs':
        path, nodes_expanded = uniform_cost_search(grid, start, goal)
    elif planner_name == 'astar':
        path, nodes_expanded = astar(grid, start, goal)
    else:
        raise ValueError('Unknown planner')
    elapsed = time.time() - start_time
    cost = grid.path_cost(path)
    return {'planner': planner_name, 'path': path, 'cost': cost, 'nodes': nodes_expanded, 'time': elapsed}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--planner', choices=['bfs','ucs','astar','sa'], default='astar')
    parser.add_argument('--map', required=False, default='maps/small.map')
    parser.add_argument('--start', nargs=2, type=int)
    parser.add_argument('--goal', nargs=2, type=int)
    parser.add_argument('--visual', action='store_true')
    parser.add_argument('--experiment', choices=['batch','single'], default='single')
    args = parser.parse_args()

    ensure_dir('results')

    grid = Grid.from_file(args.map)

    if args.experiment == 'single':
        if not args.start or not args.goal:
            start = grid.find_symbol('S') or (0,0)
            goal = grid.find_symbol('G') or (grid.rows-1, grid.cols-1)
        else:
            start = (args.start[0], args.start[1])
            goal = (args.goal[0], args.goal[1])

        if args.planner == 'sa':
            log = simulated_annealing_replan(grid, start, goal, visual=args.visual)
            log_result('results/sa_log.csv', log)
            print('SA replanning log saved to results/sa_log.csv')
            return

        result = run_planner(args.planner, grid, start, goal, visualize=args.visual)
        print(result)
        if args.visual:
            visualize_path(grid, result['path'])
        log_result('results/single_run.csv', [result])

    else:  # batch experiments across maps and planners
        maps = ['maps/small.map','maps/medium.map','maps/large.map','maps/dynamic.map']
        planners = ['bfs','ucs','astar']
        rows = []
        for m in maps:
            grid = Grid.from_file(m)
            start = grid.find_symbol('S') or (0,0)
            goal = grid.find_symbol('G') or (grid.rows-1, grid.cols-1)
            for p in planners:
                res = run_planner(p, grid, start, goal)
                res['map'] = os.path.basename(m)
                rows.append(res)
                print(f"Map={m} Planner={p} cost={res['cost']} nodes={res['nodes']} time={res['time']:.3f}s")
        keys = ['map','planner','cost','nodes','time']
        with open('results/batch_results.csv','w',newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in rows:
                writer.writerow({k:r.get(k,'') for k in keys})
        print('Batch experiment finished. Results -> results/batch_results.csv')

if __name__ == '__main__':
    main()
