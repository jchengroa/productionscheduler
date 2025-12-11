import math

class Task:
    def __init__(self, tid, urgency, deadline, machine_time, target_ws):
        self.tid = tid
        self.urgency = int(urgency)
        self.deadline = int(deadline)
        self.machine_time = int(machine_time)
        self.target_ws = int(target_ws)
        self.priority = 0

    def __repr__(self):
        return f"{self.tid}(P={self.priority}, WS={self.target_ws})"

# STEP 1: Load tasks
def load_tasks(filename):
    tasks = []
    with open(filename, "r") as f:
        next(f) 
        for line in f:
            if line.strip() == "":
                continue
            tid, urg, dl, mt, ws = line.split()
            tasks.append(Task(tid, urg, dl, mt, ws))
    return tasks

# STEP 2: Compute priority dynamically
def compute_priorities(tasks):
    for t in tasks:
        # formula for priority
        t.priority = (t.urgency * 3) + (100 - t.deadline) + (t.machine_time * 2)
    return tasks

# STEP 3: Comb Sort
def comb_sort(arr):
    n = len(arr)
    gap = n
    shrink = 1.3
    swapped = True

    while gap > 1 or swapped:
        gap = int(gap / shrink)
        if gap < 1:
            gap = 1
        swapped = False
        for i in range(n - gap):
            if arr[i].priority < arr[i + gap].priority:
                arr[i], arr[i + gap] = arr[i + gap], arr[i]
                swapped = True
    return arr


# STEP 4: Load factory graph
def load_graph(filename):
    matrix = []
    with open(filename, "r") as f:
        for line in f:
            row = list(map(int, line.split()))
            matrix.append(row)
    return matrix


# DIJKSTRA ALGORITHM
def dijkstra(matrix, start):
    n = len(matrix)
    dist = [math.inf] * n
    visited = [False] * n
    dist[start] = 0

    for _ in range(n):
        min_dist = math.inf
        u = -1
        for i in range(n):
            if not visited[i] and dist[i] < min_dist:
                min_dist = dist[i]
                u = i

        if u == -1:
            break
        visited[u] = True

        for v in range(n):
            w = matrix[u][v]
            if w > 0 and not visited[v]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
    return dist


# SHORTEST PATH RECONSTRUCTION
def shortest_path(matrix, start, target, dist):
    n = len(matrix)
    path = [target]
    current = target

    while current != start:
        found_prev = False
        for prev in range(n):
            w = matrix[prev][current]
            if w > 0 and dist[prev] + w == dist[current]:
                path.append(prev)
                current = prev
                found_prev = True
                break
        if not found_prev:
            return ["NO PATH"]
    path.reverse()
    return path

# MAIN PROGRAM

# Load tasks
tasks = load_tasks("tasks.txt")

# Compute priorities
compute_priorities(tasks)

# Sort tasks by priority
comb_sort(tasks)

# Load factory graph
graph = load_graph("workstation_graph.txt")

max_ws = max(t.target_ws for t in tasks)
if max_ws >= len(graph):
    raise ValueError(f"Task references workstation {max_ws}, but graph has only {len(graph)} nodes.")

current_ws = 0
optimized_route = []

for t in tasks:
    dist = dijkstra(graph, current_ws)
    path = shortest_path(graph, current_ws, t.target_ws, dist)
    optimized_route.append((t.tid, path))
    current_ws = t.target_ws

# Output results
with open("schedule.txt", "w") as f:
    f.write("OPTIMIZED ROUTE:\n")
    for tid, path in optimized_route:
        f.write(f"Task {tid}: Path {path}\n")
    f.write("\nSORTED TASK ORDER:\n")
    for t in tasks:
        f.write(f"{t.tid} Priority: {t.priority} Target Work Station: {t.target_ws}\n")

print("Schedule saved to schedule.txt")