import matplotlib.pyplot as plt
import csv
import os


def ensure_dir(p):
    os.makedirs(p, exist_ok=True)


def visualize_path(grid, path):
    fig, ax = plt.subplots()
    arr = [[0 if cell==float('inf') else cell for cell in row] for row in grid.cells]
    ax.imshow(arr)
    if path:
        ys = [p[0] for p in path]
        xs = [p[1] for p in path]
        ax.plot(xs, ys)
    plt.show()


def log_result(path, rows):
    if not rows:
        return
    keys = list(rows[0].keys())
    ensure_dir(os.path.dirname(path) or '.')
    with open(path,'w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for r in rows:
            # convert non-primitive types (like lists) to strings
            row = {k:(json.dumps(v) if not isinstance(v,(str,int,float,bool)) else v) for k,v in r.items()}
            writer.writerow(row)
