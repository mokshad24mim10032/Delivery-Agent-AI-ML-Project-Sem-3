"""Grid and map parsing utilities.
Supports integer costs, S, G, # (wall). Provides simple copy for dynamic replanning demos.
"""
from typing import List
import math

class Grid:
    def __init__(self, cells: List[List[float]], rows:int, cols:int, raw=None):
        self.cells = cells
        self.rows = rows
        self.cols = cols
        self.raw = raw or []

    @staticmethod
    def from_file(path: str):
        rows = []
        raw = []
        with open(path) as f:
            for line in f:
                line = line.rstrip('\n')
                if not line:
                    continue
                if line.startswith('#MAP_META') or line.startswith('#'):
                    raw.append(line)
                    continue
                toks = line.split()
                row = []
                for t in toks:
                    if t == 'S' or t == 'G':
                        row.append(1)
                    elif t == '#':
                        row.append(float('inf'))
                    else:
                        try:
                            row.append(int(t))
                        except:
                            row.append(1)
                rows.append(row)
                raw.append(line)
        return Grid(rows, len(rows), len(rows[0]) if rows else 0, raw)

    def in_bounds(self, pos):
        r,c = pos
        return 0 <= r < self.rows and 0 <= c < self.cols

    def passable(self, pos):
        return self.in_bounds(pos) and self.cells[pos[0]][pos[1]] < float('inf')

    def neighbors(self, pos):
        r,c = pos
        for dr,dc in [(1,0),(-1,0),(0,1),(0,-1)]:
            np = (r+dr, c+dc)
            if self.in_bounds(np) and self.passable(np):
                yield np

    def cost(self, a, b):
        r,c = b
        return self.cells[r][c]

    def find_symbol(self, sym):
        for i,line in enumerate(self.raw):
            if sym in line:
                toks = line.split()
                for j,t in enumerate(toks):
                    if t == sym:
                        return (i, j)
        return None

    def path_cost(self, path):
        if not path:
            return float('inf')
        total = 0
        for i in range(1,len(path)):
            total += self.cost(path[i-1], path[i])
        return total

    def copy(self):
        return Grid([row[:] for row in self.cells], self.rows, self.cols, self.raw[:])
