import heapq
import math
import os
import random
import time
import pandas as pd

import firebase_admin
from firebase_admin import credentials, db

var1_list = []
var2_list = []
var3_list = []
var4_list = []

# Path to your Firebase service account key JSON file
cred = credentials.Certificate(os.environ['FIREBASE_CREDENTIALS'])

# Initialize the Firebase app with Realtime Database URL
firebase_admin.initialize_app(cred, {
    'databaseURL': os.environ['FIREBASE_DATABASE_URL']
})

class Graph:
    def __init__(self):
        self.nodes = set()
        self.edges = {}
        self.costs = {}
        self.original_costs = {}  # Store original edge costs
        self.rotation_costs = {}
        self.hardcoded_motions = {} 

    def add_node(self, value):
        self.nodes.add(value)

    def add_edge(self, from_node, to_node, cost):
        self.edges.setdefault(from_node, []).append(to_node)
        self.edges.setdefault(to_node, []).append(from_node)
        # Store the original cost if not already stored
        if (from_node, to_node) not in self.original_costs:
            self.original_costs[(from_node, to_node)] = cost
            self.original_costs[(to_node, from_node)] = cost
        self.costs[(from_node, to_node)] = cost
        self.costs[(to_node, from_node)] = cost

    def add_rotation_cost(self, from_node, via_node, to_node, cost):
        self.rotation_costs[(from_node, via_node, to_node)] = cost

    def add_hardcoded_motion(self, from_node, via_node, to_node, motion):
        self.hardcoded_motions[(from_node, via_node, to_node)] = motion

# Example usage

graph = Graph()
positions = {'A': (1, 3), 'B': (2, 3), 'C': (3, 3), 'D': (0, 2), 'E': (1, 2), 'F': (2, 2), 'G': (3, 2), 'H': (4, 2), 'I': (1, 1), 'J': (2, 1), 'K': (3, 1), 'L': (2, 0)}
nodes = positions.keys()
for node in nodes:
    graph.add_node(node)

edges_with_costs = [('A', 'B', 4.5), ('A', 'D', 8.5), ('B', 'C', 4.5), ('B', 'F', 4.5), ('C', 'H', 8.5), ('D', 'E', 4.5), ('D', 'I', 8.5), ('E', 'F', 4.5), ('F', 'G', 4.5), ('F', 'J', 4.5), ('G', 'H', 4.5), ('H', 'K', 8.5), ('I', 'J', 4.5), ('J', 'K', 4.5), ('J', 'L', 3)]
for from_node, to_node, cost in edges_with_costs:
    graph.add_edge(from_node, to_node, cost)

# Adding specific rotation costs
rotation_costs = [
    ('A', 'B', 'F', 0.5),  # From A via B to F
    ('A', 'D', 'E', 0.5),  # From A via D to E
    ('B', 'F', 'E', 0.5),  # From B via A to E
    ('B', 'F', 'G', 0.5),  # From B via F to G
    ('C', 'B', 'F', 0.5),  # From C via B to F
    ('C', 'H', 'G', 0.5),  # From C via H to G
    ('E', 'F', 'B', 0.5),  # From E via D to B
    ('E', 'F', 'J', 0.5),  # From E via F to J
    ('E', 'D', 'A', 0.5),  # From E via D to A
    ('E', 'D', 'I', 0.5),  # From E via D to I
    ('F', 'B', 'A', 0.5),  # From F via B to A
    ('F', 'B', 'C', 0.5),  # From F via B to C
    ('F', 'J', 'I', 0.5),  # From F via E to I
    ('F', 'J', 'K', 0.5),  # From F via J to K
    ('G', 'F', 'B', 0.5),  # From G via F to B
    ('G', 'F', 'J', 0.5),  # From G via J to E
    ('G', 'H', 'C', 0.5),  # From G via H to C
    ('G', 'H', 'K', 0.5),  # From G via H to K
    ('I', 'J', 'F', 0.5),  # From I via J to F
    ('I', 'J', 'L', 0.5),  # From I via J to L
    ('I', 'D', 'E', 0.5),  # From I via D to E
    ('J', 'F', 'E', 0.5),  # From J via F to E
    ('J', 'F', 'G', 0.5),  # From J via F to G
    ('K', 'J', 'F', 0.5),  # From K via J to F
    ('K', 'J', 'L', 0.5),  # From K via J to L
    ('K', 'H', 'G', 0.5),  # From K via H to G
    ('L', 'J', 'I', 0.5),  # From L via J to I
    ('L', 'J', 'K', 0.5)   # From L via J to K
]

for from_node, via_node, to_node, cost in rotation_costs:
    graph.add_rotation_cost(from_node, via_node, to_node, cost)

# Add specific hardcoded motions
hardcoded_motions = [
    ('E', 'D', 'A', 'turn right'), ('E', 'D', 'I', 'turn left'),
    ('A', 'D', 'E', 'turn left'), ('I', 'D', 'E', 'turn right'), 
    ('I', 'D', 'A', 'forward'), ('A', 'D', 'I', 'forward'), ('J', 'I', 'D', 'forward'), ('B', 'A', 'D', 'forward'), 
    ('A', 'D', 'A', 'rotate 180 degrees'), ('D', 'A', 'D', 'rotate 180 degrees'), ('D', 'I', 'D', 'rotate 180 degrees'), ('I', 'D', 'I', 'rotate 180 degrees'),
    ('C', 'H', 'G', 'turn right'), ('G', 'H', 'C', 'turn left'),
    ('C', 'H', 'K', 'forward'), ('K', 'H', 'C', 'forward'), ('B', 'C', 'H', 'forward'), ('J', 'K', 'H', 'forward'),
    ('G', 'H', 'K', 'turn right'), ('K', 'H', 'G', 'turn left'),
    ('C', 'H', 'C', 'rotate 180 degrees'), ('H', 'C', 'H', 'rotate 180 degrees'), ('K', 'H', 'K', 'rotate 180 degrees'), ('H', 'K', 'H', 'rotate 180 degrees')
]
for from_node, via_node, to_node, motion in hardcoded_motions:
    graph.add_hardcoded_motion(from_node, via_node, to_node, motion)

# List of motions
motions = ['turn right', 'forward', 'turn left', 'rotate 180 degrees']

# Mapping dictionary
motion_mapping = {
    'turn left': 'L',
    'turn right': 'R',
    'forward': 'F',
    'rotate 180 degrees': 'B',
    'stop': 'S'
}

def heuristic(node, end_node, positions):
    # Simple Euclidean distance for heuristic
    return math.sqrt((positions[node][0] - positions[end_node][0]) ** 2 + (positions[node][1] - positions[end_node][1]) ** 2)

def calculate_rotation_cost(graph, prev_node, current_node, next_node):
    # Get the rotation cost if applicable
    return graph.rotation_costs.get((prev_node, current_node, next_node), 0)

# Implementing the D* Lite algorithm
class DStarLite:
    def __init__(self, graph, start, goal, positions):
        self.graph = graph
        self.s_start = start
        self.s_goal = goal
        self.positions = positions
        self.km = 0
        self.open_list = []
        #initialize D* Lite
        self.g = {node: float('inf') for node in self.graph.nodes}
        self.rhs = {node: float('inf') for node in self.graph.nodes}
        self.rhs[self.s_goal] = 0
        self.parent = {}
        self.s_last = self.s_start  # s_last is the last position of the robot
        heapq.heappush(self.open_list, (self.calculate_key(self.s_goal), self.s_goal))
    #Priority key calculation
    def calculate_key(self, s):
        val = min(self.g[s], self.rhs[s]) + heuristic(self.s_start, s, self.positions) + self.km
        return (val, min(self.g[s], self.rhs[s]))
    #update node if value is inconsistent
    def update_vertex(self, s):
        if s != self.s_goal:
            min_rhs = float('inf')
            for s_prime in self.graph.edges.get(s, []):
                cost = self.graph.costs.get((s, s_prime), float('inf'))
                if cost < float('inf'):
                    rotation_cost = calculate_rotation_cost(self.graph, self.parent.get(s), s, s_prime)
                    total_cost = cost + rotation_cost + self.g[s_prime]
                    if total_cost < min_rhs:
                        min_rhs = total_cost
            self.rhs[s] = min_rhs
        # Remove s from open list if it exists
        self.open_list = [(k, n) for (k, n) in self.open_list if n != s]
        heapq.heapify(self.open_list)
        if self.g[s] != self.rhs[s]:
            heapq.heappush(self.open_list, (self.calculate_key(s), s))
    #find path until consistent 
    def compute_shortest_path(self):
        while self.open_list and (
            self.open_list[0][0] < self.calculate_key(self.s_start) or
            self.rhs[self.s_start] != self.g[self.s_start]
        ):
            k_old, u = heapq.heappop(self.open_list)
            if k_old < self.calculate_key(u):
                heapq.heappush(self.open_list, (self.calculate_key(u), u))
            elif self.g[u] > self.rhs[u]:
                self.g[u] = self.rhs[u]
                for s in self.graph.edges.get(u, []):
                    self.update_vertex(s)
            else:
                g_old = self.g[u]
                self.g[u] = float('inf')
                self.update_vertex(u)
                for s in self.graph.edges.get(u, []):
                    self.update_vertex(s)
    #track the path from start to end
    def get_path(self):
        path = []
        u = self.s_start
        if self.g[u] == float('inf'):
            return None
        path.append(u)
        while u != self.s_goal:
            min_cost = float('inf')
            next_node = None
            for s in self.graph.edges.get(u, []):
                cost = self.graph.costs.get((u, s), float('inf'))
                if cost < float('inf'):
                    rotation_cost = calculate_rotation_cost(self.graph, self.parent.get(u), u, s)
                    total_cost = cost + rotation_cost + self.g[s]
                    if total_cost < min_cost:
                        min_cost = total_cost
                        next_node = s
            if next_node is None:
                return None
            path.append(next_node)
            self.parent[next_node] = u
            u = next_node
        return path
    #modify the cost and key
    def modify_cost(self, u, v, new_cost):
        old_cost = self.graph.costs.get((u, v), float('inf'))
        self.graph.costs[(u, v)] = new_cost
        self.graph.costs[(v, u)] = new_cost  # Assuming undirected graph
        self.km += heuristic(self.s_last, self.s_start, self.positions)
        self.s_last = self.s_start
        self.update_vertex(u)
        self.update_vertex(v)

# Motion decision functions
def define_direction(current, next, positions):
    # Hardcoded directions for specific node pairs
    if current == "I" and next == "D":
        return "north"
    if current == "D" and next == "I":
        return "east"
    if current == "A" and next == "D":
        return "south"
    if current == "D" and next == "A":
        return "east"
    if current == "K" and next == "H":
        return "north"
    if current == "H" and next == "K":
        return "west"
    if current == "C" and next == "H":
        return "south"
    if current == "H" and next == "C":
        return "west"

    x1, y1 = positions[current]
    x2, y2 = positions[next]
    if x1 == x2:
        if y2 > y1:
            return 'north' 
        else:
            return 'south'
    elif y1 == y2:
        if x2 > x1:
            return 'east' 
        else:
            return 'west'
    else:
        # For diagonal movements or undefined directions
        return 'undefined'

def determine_motion(previous_direction, current_direction):
    directions = {
        ('north', 'north'): 'forward',
        ('north', 'east'): 'turn right',
        ('north', 'west'): 'turn left',
        ('east', 'east'): 'forward',
        ('east', 'south'): 'turn right',
        ('east', 'north'): 'turn left',
        ('south', 'south'): 'forward',
        ('south', 'west'): 'turn right',
        ('south', 'east'): 'turn left',
        ('west', 'west'): 'forward',
        ('west', 'north'): 'turn right',
        ('west', 'south'): 'turn left',
        ('north', 'south'): 'rotate 180 degrees',
        ('south', 'north'): 'rotate 180 degrees',
        ('east', 'west'): 'rotate 180 degrees',
        ('west', 'east'): 'rotate 180 degrees',
    }
    return directions.get((previous_direction, current_direction), 'forward')

def motion_decision(path, graph, positions, initial_direction):
    if not path or len(path) < 2:
        return ["No motion needed"]

    motions = []
    prev_dir = initial_direction
    for i in range(len(path)-1):
        prev_node = path[i-1] if i > 0 else last_path  # Correctly set previous node
        curr = path[i]
        next = path[i+1]
        curr_dir = define_direction(curr, next, positions)

        # Determine the motion, considering hardcoded motions first
        if (prev_node, curr, next) in graph.hardcoded_motions:
            motion = graph.hardcoded_motions[(prev_node, curr, next)]
            # Debug statement
            print(f"Using hardcoded motion for ({prev_node}, {curr}, {next}): {motion}")
        else:
            motion = determine_motion(prev_dir, curr_dir)
            # Debug statement
            print(f"Determined motion from {prev_dir} to {curr_dir}: {motion}")
        
        motions.append(motion)
        prev_dir = curr_dir  # Update to current direction for the next transition
    motions.append('stop')

    return motions

last_direction = 'start'  # Initialize to a neutral starting direction
last_path = 'end'

store_cmd = 50
pick_cmd = 0

store_count = 0  
pick_count = 0

current_node = 'L'

get_ref = db.reference('/car_ready')
car_ready = 1

def choosePath(path, str_path, total_cost, store_count, pick_count, dstar):
    global last_direction
    global last_path
    if path:
        print(f"Initial Path: {path}, Total Cost: {total_cost}")

        # Randomly decide whether to introduce an obstacle
        introduce_obstacle = True

        if introduce_obstacle and len(path) > 2:
            # Randomly select an edge along the current path to block
            obstacle_edges = []
            for i in range(len(path) - 1):
                obstacle_edges.append((path[i], path[i+1]))

            # Randomly select an edge to introduce an obstacle
            obstacle_edge = ['J','F']
            # Ensure the obstacle is not between 'L' and any node
            while 'L' in obstacle_edge:
                obstacle_edge = random.choice(obstacle_edges)
            print(f"Introducing obstacle between nodes: {obstacle_edge[0]} and {obstacle_edge[1]}")

            # Modify the cost of the edge to simulate an obstacle
            dstar.modify_cost(obstacle_edge[0], obstacle_edge[1], float('inf'))

            # Recompute the shortest path dynamically
            dstar.compute_shortest_path()

            # Get the new path
            new_path = dstar.get_path()
            if new_path:
                print(f"New Path after obstacle: {new_path}")
                path = new_path
                str_path = ''.join(path)
                total_cost = dstar.g[dstar.s_start]
            else:
                print("No path found after introducing obstacle.")
                # Restore the edge cost back to original before returning
                original_cost = graph.original_costs[(obstacle_edge[0], obstacle_edge[1])]
                dstar.modify_cost(obstacle_edge[0], obstacle_edge[1], original_cost)
                return path, str_path, total_cost

            # Restore the edge cost back to original after replanning
            original_cost = graph.original_costs[(obstacle_edge[0], obstacle_edge[1])]
            dstar.modify_cost(obstacle_edge[0], obstacle_edge[1], original_cost)
        else:
            print("No obstacle introduced or path too short for obstacle.")

        # Recalculate motions based on the new path
        motions = motion_decision(path, graph, positions, last_direction)
        print(f"Path length: {len(path)}, Motions length: {len(motions)}")
        for i, motion in enumerate(motions):
            if (i + 1 >= len(path)):
                print("STOP at : " + path[i])
                break
            print(f"Move from {path[i]} to {path[i+1]}: {motion}")

        # Update last_direction based on the last segment of the current path
        if len(path) > 1:
            last_direction = define_direction(path[-2], path[-1], positions)
            last_path = path[-2]
            print("path -2:", path[-2])
            print("path -1:", path[-1])
            print("last_path:", last_path)
            print("last_direction:", last_direction)
            
            # Convert motions using the mapping
            translated_motions = [motion_mapping[motion] for motion in motions if motion in motion_mapping]

            # Combine translated motions into one string
            combined_motions = ''.join(translated_motions)

            print("Combined Motions:", combined_motions)

            path_ref = db.reference('/')
            path_ref.set({
                'path': str_path,
                'cost': total_cost,
                'motion': combined_motions,
                'store': store_count,
                'pick': pick_count,
                'car_ready': 0
            })
    else:
        print("No path found.")

    return path, str_path, total_cost

while store_count < store_cmd or pick_count < pick_cmd:

    # Start with STORE from node L
    if (store_count == 0 or current_node == 'L') and store_count != store_cmd and pick_count != pick_cmd:
        node_store = random.choice(list(graph.nodes))
        while node_store == 'L':
            node_store = random.choice(list(graph.nodes))

        # Initialize D* Lite algorithm
        dstar = DStarLite(graph, current_node, node_store, positions)
        dstar.compute_shortest_path()
        path = dstar.get_path()
        str_path = ''.join(path) if path else ''
        total_cost = dstar.g[current_node]

        store_count += 1  # STORE counter
        path_ref = db.reference('/car')
        path_ref.set({
                    'car_read': 0
                })
        path, str_path, total_cost = choosePath(path, str_path, total_cost, store_count, pick_count, dstar)
        path_ref = db.reference('/car')
        path_ref.set({
                    'car_read': 1
                })
        var1_list.append(path)
        var2_list.append(store_count)
        var3_list.append(pick_count)
        var4_list.append(total_cost)
        car_ready = 0
        while (car_ready == 0):
            car_ready = get_ref.get()
            time.sleep(1.5)

        current_node = node_store

    if store_count != store_cmd and pick_count != pick_cmd:
        node_pick = random.choice(list(graph.nodes))
        while node_pick == 'L' or node_pick == current_node:
            node_pick = random.choice(list(graph.nodes))

        # Initialize D* Lite for pick path
        dstar_pick = DStarLite(graph, current_node, node_pick, positions)
        dstar_pick.compute_shortest_path()
        path1 = dstar_pick.get_path()
        str_path1 = ''.join(path1) if path1 else ''
        total_cost_pick = dstar_pick.g[current_node]

        # Initialize D* Lite for store path
        dstar_store = DStarLite(graph, current_node, 'L', positions)
        dstar_store.compute_shortest_path()
        path2 = dstar_store.get_path()
        str_path2 = ''.join(path2) if path2 else ''
        total_cost_store = dstar_store.g[current_node]

        if total_cost_pick <= total_cost_store:
            print("PICK FIRST")
            pick_count += 1
            path_ref = db.reference('/car')
            path_ref.set({
                    'car_read': 0
                    })
            path, str_path, total_cost = choosePath(path1, str_path1, total_cost_pick, store_count, pick_count, dstar_pick)
            var1_list.append(path1)
            var2_list.append(store_count)
            var3_list.append(pick_count)
            var4_list.append(total_cost)
            path_ref = db.reference('/car')
            path_ref.set({
                    'car_read': 1
                    })
            car_ready = 0
            while (car_ready == 0):
                car_ready = get_ref.get()
                time.sleep(2)

            current_node = node_pick

            # Return to 'L'
            dstar_return = DStarLite(graph, current_node, 'L', positions)
            dstar_return.compute_shortest_path()
            path1 = dstar_return.get_path()
            str_path1 = ''.join(path1) if path1 else ''
            if path1:
                path_ref = db.reference('/car')
                path_ref.set({
                        'car_read': 0
                        })
                path, str_path, total_cost = choosePath(path1, str_path1, dstar_return.g[current_node], store_count, pick_count, dstar_return)
                path_ref = db.reference('/car')
                path_ref.set({
                        'car_read': 1
                        })
                var1_list.append(path1)
                var2_list.append(store_count)
                var3_list.append(pick_count)
                var4_list.append(total_cost)
                car_ready = 0
                while (car_ready == 0):
                    car_ready = get_ref.get()
                    time.sleep(2)

            current_node = 'L'
            print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost_pick}")

        else:
            print("STORE FIRST")
            path_ref = db.reference('/car')
            path_ref.set({
                    'car_read': 0
                    })
            path, str_path, total_cost = choosePath(path2, str_path2, total_cost_store, store_count, pick_count, dstar_store)
            path_ref = db.reference('/car')
            path_ref.set({
                    'car_read': 1
                    })
            var1_list.append(path2)
            var2_list.append(store_count)
            var3_list.append(pick_count)
            var4_list.append(total_cost)
            car_ready = 0
            while (car_ready == 0):
                car_ready = get_ref.get()
                time.sleep(1.5)
            current_node = 'L'
            print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost_store}")

    if store_count == store_cmd and pick_count != pick_cmd:
        print("pick again")
        node_pick = random.choice(list(graph.nodes))
        while node_pick == 'L':
            node_pick = random.choice(list(graph.nodes))

        dstar_pick = DStarLite(graph, current_node, node_pick, positions)
        dstar_pick.compute_shortest_path()
        path1 = dstar_pick.get_path()
        str_path1 = ''.join(path1) if path1 else ''
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 0
                })
        path, str_path, total_cost = choosePath(path1, str_path1, dstar_pick.g[current_node], store_count, pick_count, dstar_pick)
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 1
                })
        car_ready = 0
        var1_list.append(path1)
        var2_list.append(store_count)
        var3_list.append(pick_count)
        var4_list.append(total_cost)
        while (car_ready == 0):
            car_ready = get_ref.get()
            time.sleep(1.5)

        current_node = node_pick

        dstar_return = DStarLite(graph, current_node, 'L', positions)
        dstar_return.compute_shortest_path()
        path1 = dstar_return.get_path()
        str_path1 = ''.join(path1) if path1 else ''
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 0
                })
        path, str_path, total_cost = choosePath(path1, str_path1, dstar_return.g[current_node], store_count, pick_count, dstar_return)
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 1
                })
        car_ready = 0
        var1_list.append(path1)
        var2_list.append(store_count)
        var3_list.append(pick_count)
        var4_list.append(total_cost)
        while (car_ready == 0):
            car_ready = get_ref.get()
            time.sleep(1.5)
        current_node = 'L'
        print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {dstar_return.g[current_node]}")

        pick_count += 1

    if store_count != store_cmd and pick_count == pick_cmd:
        node_store = random.choice(list(graph.nodes))
        while node_store == 'L':
            node_store = random.choice(list(graph.nodes))

        dstar_store = DStarLite(graph, current_node, node_store, positions)
        dstar_store.compute_shortest_path()
        path = dstar_store.get_path()
        str_path = ''.join(path) if path else ''
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 0
                })
        path, str_path, total_cost = choosePath(path, str_path, dstar_store.g[current_node], store_count, pick_count, dstar_store)
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 1
                })
        car_ready = 0
        var1_list.append(path)
        var2_list.append(store_count)
        var3_list.append(pick_count)
        var4_list.append(total_cost)
        while (car_ready == 0):
            car_ready = get_ref.get()
            time.sleep(1.5)

        current_node = node_store

        print(" go back to L")

        dstar_return = DStarLite(graph, current_node, 'L', positions)
        dstar_return.compute_shortest_path()
        path = dstar_return.get_path()
        str_path = ''.join(path) if path else ''
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 0
                })
        path, str_path, total_cost = choosePath(path, str_path, dstar_return.g[current_node], store_count, pick_count, dstar_return)
        path_ref = db.reference('/car')
        path_ref.set({
                'car_read': 1
                })
        car_ready = 0
        var1_list.append(path)
        var2_list.append(store_count)
        var3_list.append(pick_count)
        var4_list.append(total_cost)
        while (car_ready == 0):
            car_ready = get_ref.get()
            time.sleep(1.5)

        current_node = 'L'
        store_count += 1
        print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {dstar_return.g[current_node]}")

df = pd.DataFrame({'path': var1_list, 'store': var2_list, 'pick': var3_list, 'cost': var4_list})
full_path = 'agv_run.csv'
df.to_csv(full_path, index=False)
print("CSV created")
