import heapq
import math
import random
import pandas as pd
import time

# Initialize lists to collect data
var1_list = []
var2_list = []
var3_list = []
total_cost_list = []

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

# Initialize the graph
graph = Graph()
positions = {
    'A': (1, 3), 'B': (2, 3), 'C': (3, 3), 'D': (0, 2),
    'E': (1, 2), 'F': (2, 2), 'G': (3, 2), 'H': (4, 2),
    'I': (1, 1), 'J': (2, 1), 'K': (3, 1), 'L': (2, 0)
}
nodes = positions.keys()
for node in nodes:
    graph.add_node(node)

edges_with_costs = [
    ('A', 'B', 4.5), ('A', 'D', 8.5), ('B', 'C', 4.5),
    ('B', 'F', 4.5), ('C', 'H', 8.5), ('D', 'E', 4.5),
    ('D', 'I', 8.5), ('E', 'F', 4.5), ('F', 'G', 4.5),
    ('F', 'J', 4.5), ('G', 'H', 4.5), ('H', 'K', 8.5),
    ('I', 'J', 4.5), ('J', 'K', 4.5), ('J', 'L', 3)
]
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

def heuristic(node, end_node, positions):
    # Simple Euclidean distance for heuristic
    return math.sqrt(
        (positions[node][0] - positions[end_node][0]) ** 2 +
        (positions[node][1] - positions[end_node][1]) ** 2
    )

def calculate_rotation_cost(graph, prev_node, current_node, next_node):
    # Get the rotation cost if applicable
    return graph.rotation_costs.get((prev_node, current_node, next_node), 0)

# Implementing the D* algorithm
class DStar:
    def __init__(self, graph, start, goal, positions):
        self.graph = graph
        self.start = start
        self.goal = goal
        self.positions = positions
        self.open_list = []
        self.g = {node: float('inf') for node in self.graph.nodes}
        self.rhs = {node: float('inf') for node in self.graph.nodes}
        self.parent = {}
        self.km = 0  # Key modifier for handling changes

    def calculate_key(self, node):
        g_rhs = min(self.g[node], self.rhs[node])
        return (
            g_rhs + heuristic(self.start, node, self.positions) + self.km,
            g_rhs
        )

    def initialize(self):
        self.rhs[self.goal] = 0
        heapq.heappush(
            self.open_list,
            (self.calculate_key(self.goal), self.goal)
        )

    def update_vertex(self, u):
        if u != self.goal:
            min_rhs = float('inf')
            for s in self.graph.edges.get(u, []):
                cost = self.graph.costs.get((u, s), float('inf'))
                if cost < float('inf'):
                    rotation_cost = calculate_rotation_cost(
                        self.graph, self.parent.get(u), u, s
                    )
                    total_cost = cost + rotation_cost
                    min_rhs = min(min_rhs, self.g[s] + total_cost)
            self.rhs[u] = min_rhs
        # Remove u from open_list if it exists
        self.open_list = [(k, n) for (k, n) in self.open_list if n != u]
        heapq.heapify(self.open_list)
        if self.g[u] != self.rhs[u]:
            heapq.heappush(self.open_list, (self.calculate_key(u), u))

    def compute_shortest_path(self):
        while self.open_list and (
            self.open_list[0][0] < self.calculate_key(self.start) or
            self.rhs[self.start] != self.g[self.start]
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

    def get_path(self):
        path = []
        u = self.start
        if self.g[u] == float('inf'):
            return None
        path.append(u)
        while u != self.goal:
            min_cost = float('inf')
            next_node = None
            for s in self.graph.edges.get(u, []):
                cost = self.graph.costs.get((u, s), float('inf'))
                if cost < float('inf'):
                    rotation_cost = calculate_rotation_cost(
                        self.graph, self.parent.get(u), u, s
                    )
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

    def modify_cost(self, u, v, new_cost):
        print(f"Modification at {u} to {v} = {new_cost}")
        self.graph.costs[(u, v)] = new_cost
        self.graph.costs[(v, u)] = new_cost  # Assuming undirected graph
        self.update_vertex(u)
        self.update_vertex(v)

# Main simulation function
def simulate():
    store_cmd = 0
    pick_cmd = 50

    # Create an Excel writer object
    full_path = 'd_star_results.xlsx'
    writer = pd.ExcelWriter(full_path, engine='openpyxl')

    while store_cmd <= 50 and pick_cmd >= 0:
        print(f"\nStarting simulation for store_cmd={store_cmd}, pick_cmd={pick_cmd}")

        # Lists to collect data for this store_cmd and pick_cmd combination
        total_cost_list = []  # Total costs
        total_route_list = []

        # Run the simulation 10 times per store_cmd and pick_cmd combination
        for run in range(10):
            print(f"\nRun {run+1} for store_cmd={store_cmd}, pick_cmd={pick_cmd}")
            current_node = 'L'
            store_count = 0
            pick_count = 0
            total_cost = 0  # Reset total cost for each run
            total_route = 0

            # Main loop from your provided code
            while store_count < store_cmd or pick_count < pick_cmd:

                # Start with STORE from node L
                if (store_count == 0 or current_node == 'L') and store_count != store_cmd and pick_count != pick_cmd:
                    node_store = random.choice(list(graph.nodes))
                    while node_store == 'L':
                        node_store = random.choice(list(graph.nodes))

                    # Initialize D* algorithm
                    dstar = DStar(graph, current_node, node_store, positions)
                    dstar.initialize()
                    dstar.compute_shortest_path()
                    path = dstar.get_path()
                    str_path = ''.join(path) if path else ''
                    total_cost_path = dstar.g[current_node]

                    store_count += 1  # STORE counter

                    # Remove Firebase interactions
                    choosePath(path, str_path, total_cost_path, store_count, pick_count, dstar)
                    total_cost += total_cost_path
                    total_route += 1
                    current_node = node_store

                if store_count != store_cmd and pick_count != pick_cmd:
                    node_pick = random.choice(list(graph.nodes))
                    while node_pick == 'L' or node_pick == current_node:
                        node_pick = random.choice(list(graph.nodes))

                    # Initialize D* for pick path
                    dstar_pick = DStar(graph, current_node, node_pick, positions)
                    dstar_pick.initialize()
                    dstar_pick.compute_shortest_path()
                    path1 = dstar_pick.get_path()
                    str_path1 = ''.join(path1) if path1 else ''
                    total_cost_pick = dstar_pick.g[current_node]

                    # Initialize D* for store path
                    dstar_store = DStar(graph, current_node, 'L', positions)
                    dstar_store.initialize()
                    dstar_store.compute_shortest_path()
                    path2 = dstar_store.get_path()
                    str_path2 = ''.join(path2) if path2 else ''
                    total_cost_store = dstar_store.g[current_node]

                    if total_cost_pick <= total_cost_store:
                        print("PICK FIRST")
                        pick_count += 1

                        # Remove Firebase interactions
                        choosePath(path1, str_path1, total_cost_pick, store_count, pick_count, dstar_pick)
                        total_cost += total_cost_pick
                        total_route += 1
                        current_node = node_pick

                        # Return to 'L'
                        dstar_return = DStar(graph, current_node, 'L', positions)
                        dstar_return.initialize()
                        dstar_return.compute_shortest_path()
                        path1_return = dstar_return.get_path()
                        str_path1_return = ''.join(path1_return) if path1_return else ''
                        total_cost_return = dstar_return.g[current_node]
                        if path1_return:
                            choosePath(path1_return, str_path1_return, total_cost_return, store_count, pick_count, dstar_return)
                            total_cost += total_cost_return
                            total_route += 1
                        current_node = 'L'
                        print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")

                    else:
                        print("STORE FIRST")
                        # Remove Firebase interactions
                        choosePath(path2, str_path2, total_cost_store, store_count, pick_count, dstar_store)
                        total_cost += total_cost_store
                        total_route += 1
                        current_node = 'L'
                        print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")

                if store_count == store_cmd and pick_count != pick_cmd:
                    print("pick again")
                    node_pick = random.choice(list(graph.nodes))
                    while node_pick == 'L':
                        node_pick = random.choice(list(graph.nodes))

                    dstar_pick = DStar(graph, current_node, node_pick, positions)
                    dstar_pick.initialize()
                    dstar_pick.compute_shortest_path()
                    path1 = dstar_pick.get_path()
                    str_path1 = ''.join(path1) if path1 else ''
                    total_cost_pick = dstar_pick.g[current_node]

                    # Remove Firebase interactions
                    choosePath(path1, str_path1, total_cost_pick, store_count, pick_count, dstar_pick)
                    total_cost += total_cost_pick
                    total_route += 1
                    current_node = node_pick

                    dstar_return = DStar(graph, current_node, 'L', positions)
                    dstar_return.initialize()
                    dstar_return.compute_shortest_path()
                    path1_return = dstar_return.get_path()
                    str_path1_return = ''.join(path1_return) if path1_return else ''
                    total_cost_return = dstar_return.g[current_node]
                    choosePath(path1_return, str_path1_return, total_cost_return, store_count, pick_count, dstar_return)
                    total_cost += total_cost_return
                    total_route += 1
                    current_node = 'L'
                    print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")

                    pick_count += 1

                if store_count != store_cmd and pick_count == pick_cmd:
                    node_store = random.choice(list(graph.nodes))
                    while node_store == 'L':
                        node_store = random.choice(list(graph.nodes))

                    dstar_store = DStar(graph, current_node, node_store, positions)
                    dstar_store.initialize()
                    dstar_store.compute_shortest_path()
                    path = dstar_store.get_path()
                    str_path = ''.join(path) if path else ''
                    total_cost_store = dstar_store.g[current_node]

                    # Remove Firebase interactions
                    choosePath(path, str_path, total_cost_store, store_count, pick_count, dstar_store)
                    total_cost += total_cost_store
                    total_route += 1
                    current_node = node_store

                    print(" go back to L")

                    dstar_return = DStar(graph, current_node, 'L', positions)
                    dstar_return.initialize()
                    dstar_return.compute_shortest_path()
                    path_return = dstar_return.get_path()
                    str_path_return = ''.join(path_return) if path_return else ''
                    total_cost_return = dstar_return.g[current_node]

                    # Remove Firebase interactions
                    choosePath(path_return, str_path_return, total_cost_return, store_count, pick_count, dstar_return)
                    total_cost += total_cost_return
                    total_route += 1
                    current_node = 'L'
                    store_count += 1
                    print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")

            # Append the total cost of this run to the list
            total_cost_list.append(total_cost)
            total_route_list.append(total_route)

        # After 10 runs, calculate the average total cost
        average_total_cost = sum(total_cost_list) / len(total_cost_list)
        average_total_route = sum(total_route_list) / len(total_route_list)

        # Prepare DataFrame with total costs and average
        df = pd.DataFrame({
            'Run': list(range(1, len(total_cost_list) + 1)),
            'Total Cost': total_cost_list,
            'Total Route' : total_route_list
            })

        # Add the average total cost as a new row
        df.loc[len(df)] = ['Average', average_total_cost, average_total_route]

        # Write to Excel sheet named with store_cmd and pick_cmd values
        sheet_name = f"Store{store_cmd}_Pick{pick_cmd}"
        df.to_excel(writer, sheet_name=sheet_name, index=False)
        print(f"Data written to sheet: {sheet_name}")

        # Update store_cmd and pick_cmd for next combination
        store_cmd += 5
        pick_cmd -= 5

        if store_cmd > 50 or pick_cmd < 0:
            break  # End the simulation

    # Save and close the Excel writer
    writer.close()
    print(f"Excel file created: {full_path}")

# Assuming choosePath function is defined as per your main code
def choosePath(path, str_path, total_cost_path, store_count, pick_count, dstar):
    if path:
        print(f"Initial Path: {path}, Total Cost: {total_cost_path}")

        # Randomly decide whether to introduce an obstacle
        introduce_obstacle = True

        if introduce_obstacle and len(path) > 2:
            # Randomly select an edge along the current path to block
            obstacle_edges = []
            for i in range(len(path) - 1):
                obstacle_edges.append((path[i], path[i+1]))

            #constant obstacle at JF
            #obstacle_edge = ['J','F']

            # Randomly select an edge to introduce an obstacle
            obstacle_edge = random.choice(obstacle_edges)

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
                total_cost_path = dstar.g[dstar.start]
            else:
                print("No path found after introducing obstacle.")
                # Restore the edge cost back to original before returning
                original_cost = graph.original_costs[(obstacle_edge[0], obstacle_edge[1])]
                dstar.modify_cost(obstacle_edge[0], obstacle_edge[1], original_cost)
                return

            # Restore the edge cost back to original after replanning
            original_cost = graph.original_costs[(obstacle_edge[0], obstacle_edge[1])]
            dstar.modify_cost(obstacle_edge[0], obstacle_edge[1], original_cost)
        else:
            print("No obstacle introduced or path too short for obstacle.")
    else:
        print("No path found.")

if __name__ == '__main__':
    simulate()
