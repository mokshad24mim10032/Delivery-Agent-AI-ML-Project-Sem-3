"""Implementations of BFS, Uniform-cost (Dijkstra/UCS), A*, and a simple Simulated Annealing local-search for replanning."""
from collections import deque
import time
from heapdict import heapdict
import math
import random


def bfs(grid, start, goal):
    frontier = deque([start])
    came_from = {start:None}
    nodes = 0
    while frontier:
        nodes += 1
        cur = frontier.popleft()
        if cur == goal:
            break
        for n in grid.neighbors(cur):
            if n not in came_from:
                came_from[n] = cur
                frontier.append(n)
    path = reconstruct(came_from, start, goal)
    return path, nodes


def uniform_cost_search(grid, start, goal):
    pq = heapdict()
    pq[start] = 0
    cost_so_far = {start:0}
    came_from = {start:None}
    nodes = 0
    while pq:
        nodes += 1
        cur, cur_cost = pq.popitem()
        if cur == goal:
            break
        for n in grid.neighbors(cur):
            new_cost = cost_so_far[cur] + grid.cost(cur,n)
            if n not in cost_so_far or new_cost < cost_so_far[n]:
                cost_so_far[n] = new_cost
                pq[n] = new_cost
                came_from[n] = cur
    path = reconstruct(came_from, start, goal)
    return path, nodes


def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


def astar(grid, start, goal):
    pq = heapdict()
    pq[start] = 0
    cost_so_far = {start:0}
    came_from = {start:None}
    nodes = 0
    while pq:
        nodes += 1
        cur, _ = pq.popitem()
        if cur == goal:
            break
        for n in grid.neighbors(cur):
            new_cost = cost_so_far[cur] + grid.cost(cur,n)
            if n not in cost_so_far or new_cost < cost_so_far[n]:
                cost_so_far[n] = new_cost
                priority = new_cost + heuristic(n, goal)
                pq[n] = priority
                came_from[n] = cur
    path = reconstruct(came_from, start, goal)
    return path, nodes


def reconstruct(came_from, start, goal):
    if goal not in came_from:
        return []
    cur = goal
    path = []
    while cur is not None:
        path.append(cur)
        cur = came_from.get(cur)
    path.reverse()
    return path


def simulated_annealing_replan(grid, start, goal, visual=False):
    path, nodes = astar(grid, start, goal)
    log = []
    log.append({'event':'initial_plan','path':path,'cost':grid.path_cost(path)})

    if len(path) < 5:
        log.append({'event':'no_replan_needed','reason':'short_path'})
        return log
    block_idx = len(path)//2
    block_cell = path[block_idx]

    grid_blocked = grid.copy()
    grid_blocked.cells[block_cell[0]][block_cell[1]] = float('inf')
    log.append({'event':'obstacle_appeared','cell':block_cell})

    new_path, nodes2 = astar(grid_blocked, start, goal)
    if new_path:
        log.append({'event':'astar_replanned','path':new_path,'cost':grid_blocked.path_cost(new_path)})
        return log

    best = path[:]
    best_cost = grid_blocked.path_cost(best)
    T0 = 1.0
    Tmin = 1e-3
    alpha = 0.99
    T = T0
    iter = 0
    while T > Tmin and iter < 1000:
        iter += 1
        i = random.randint(1, max(1,len(path)-2))
        a = best[max(0,i-2)]
        b = best[min(len(best)-1,i+2)]
        subpath, _ = uniform_cost_search(grid_blocked, a, b)
        if not subpath:
            T *= alpha
            continue
        candidate = best[:max(0,i-2)] + subpath + best[min(len(best)-1,i+2)+1:]
        cand_cost = grid_blocked.path_cost(candidate)
        if cand_cost < best_cost or random.random() < math.exp((best_cost - cand_cost)/T):
            best = candidate
            best_cost = cand_cost
            log.append({'event':'sa_accept','iter':iter,'cost':best_cost})
        T *= alpha
    if best:
        log.append({'event':'sa_result','path':best,'cost':best_cost})
    else:
        log.append({'event':'sa_failed'})
    return log
