import heapq
import math
import random
import pandas as pd


# Define the graph with 11 nodes 1m/s
# graph = {
#     'A': {'B': 2.5, 'D': 8},
#     'B': {'A': 2.5, 'C': 2.5, 'F': 5},
#     'C': {'B': 2.5, 'H': 8},
#     'D': {'A': 8, 'E': 2.5, 'I': 8},
#     'E': {'D': 2.5, 'F': 2.5},
#     'F': {'B': 5, 'E': 2.5, 'G': 2.5, 'J': 5},
#     'G': {'F': 2.5, 'H': 2.5},
#     'H': {'C': 8, 'G': 2.5, 'K': 8},
#     'I': {'D': 8, 'J': 2.5},
#     'J': {'F': 5, 'I': 2.5, 'K': 2.5, 'L': 2},
#     'K': {'H': 8, 'J': 2.5},
#     'L': {'J': 2}
# }


#0.5 m/s
graph = {
    'A': {'B': 5, 'D': 15.5},
    'B': {'A': 5, 'C': 5, 'F': 10},
    'C': {'B': 5, 'H': 15.5},
    'D': {'A': 15.5, 'E': 5, 'I': 15.5},
    'E': {'D': 5, 'F': 5},
    'F': {'B': 10, 'E': 5, 'G': 5, 'J': 10},
    'G': {'F': 5, 'H': 5},
    'H': {'C': 15.5, 'G': 5, 'K': 15.5},
    'I': {'D': 15.5, 'J': 5},
    'J': {'F': 10, 'I': 5, 'K': 5, 'L': 4},
    'K': {'H': 15.5, 'J': 5},
    'L': {'J': 4}
}


# Define the rotation costs
rotation_costs = {
    'A': {'F': 0.5},
    'B': {'E': 0.5, 'G': 0.5},
    'C': {'F': 0.5},  # Rotation at B to move to E
    'E': {'B': 0.5, 'J': 0.5},
    'F': {'A': 0.5, 'C': 0.5, 'I': 0.5, 'K': 0.5},
    'G': {'B': 0.5, 'J': 0.5},
    'I': {'F': 0.5, 'L': 0.5},  # Rotation at E to move to F
    'J': {'E': 0.5, 'G': 0.5},
    'K': {'F': 0.5, 'L': 0.5},
    'L': {'I': 0.5, 'K': 0.5}  # Rotation at J to move to L
}

def calculate_time(path):
    time = 0
    i = None
    for i in range(len(path) - 1):
        if i == 0:  # special case for first node
            previous_node = None
        else:
            previous_node = path[i - 1]
        if i == len(path) - 1:
            next_node = None
        else:
            next_node = path[i + 1]
        if previous_node in rotation_costs and next_node in rotation_costs[previous_node]:
            time += rotation_costs[previous_node][next_node]
    return time

# Define the heuristic function using Euclidean distance estimation
def heuristic(node, end_node):
    nodes = {'A': (1, 3), 'B': (2, 3), 'C': (3, 3), 'D': (0, 2), 'E': (1, 2), 'F': (2, 2), 'G': (3, 2), 'H': (4, 2), 'I': (1, 1), 'J': (2,  1), 'K': (3, 1), 'L':(2, 0)}
    return math.sqrt((nodes[node][0] - nodes[end_node][0]) ** 2 + (nodes[node][1] - nodes[end_node][1]) ** 2)

# Define the A* algorithm
def a_star(start_node, end_node):
    open_list = []
    closed_list = set()
    heapq.heappush(open_list, (0, start_node))
    came_from = {}
    g_score = {node: float('inf') for node in graph}
    g_score[start_node] = 0
    f_score = {node: float('inf') for node in graph}
    f_score[start_node] = heuristic(start_node, end_node)

    while open_list:
        current_node = heapq.heappop(open_list)[1]
        if current_node == end_node:
            path = []
            while current_node in came_from:
                path.append(current_node)
                current_node = came_from[current_node]
            path.append(start_node)
            path.reverse()
            return path, f_score[end_node]

        closed_list.add(current_node)

        for neighbor, cost in graph[current_node].items():
            if neighbor in closed_list:
                continue
            tentative_g_score = g_score[current_node] + cost
            if tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current_node
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + heuristic(neighbor, end_node)
                heapq.heappush(open_list, (f_score[neighbor], neighbor))

    return None, None


# STORE DAN PICK COMMAND
store_cmd = 0
pick_cmd = 500

store_count = 0
pick_count = 0

total_cost = 0
total_cost_store = 0
total_cost_pick = 0

total_time = 0
total_time_store = 0
total_time_pick = 0
current_node = 'L'

var1_list = []
var2_list = []
var3_list = []

# Test the A* algorithm
print("Map for AGV is below:")
print("-----A-----B-----C-----")
print("|          |          |")
print("D----E-----F-----G----H")
print("|          |          |")
print("-----I-----J-----K-----")
print("           |           ")
print("           L           ")

        

for c in range(21):
    store_cmd = 0
    pick_cmd = 500
    store_cmd += 25 * c
    pick_cmd -= 25 * c
    for b in range(10):
        while store_count < store_cmd or pick_count < pick_cmd:

            #awal mula melakukan STORE
            if (store_count == 0 or current_node == 'L') and store_count != store_cmd and pick_count != pick_cmd: #start from node L STORE
                node_store = random.choice(list(graph.keys()))
                while node_store == 'L':
                    node_store = random.choice(list(graph.keys()))
                path, cost = a_star('L', node_store)
                if path:
                    rot_time = calculate_time(path)
                    total_cost += rot_time
                    print("path1: " + str(path) + str(rot_time))
                    total_cost_store = sum(graph[path[i]][path[i+1]] for i in range(len(path) - 1))

                    total_cost += total_cost_store
                    store_count += 1 #STORE counter
                    current_node = node_store
            #selesai melakukan STORE yang PERTAMA


            if store_count != store_cmd and pick_count != pick_cmd:
                node_pick = random.choice(list(graph.keys()))
                while node_pick == 'L':
                    node_pick = random.choice(list(graph.keys()))
                path1, cost1 = a_star(current_node, node_pick)
                path2, cost2 = a_star(current_node, 'L')
                if path1:
                    print("IF PICK")
                    print("path2: " + str(path1))
                    total_cost_pick = sum(graph[path1[i]][path1[i+1]] for i in range(len(path1) - 1))

                if path2:
                    print("IF STORE")
                    print(" go to L")
                    print("path3: " + str(path2))
                    total_cost_store = sum(graph[path2[i]][path2[i+1]] for i in range(len(path2) - 1))

                print("pick cost: " + str(total_cost_pick))
                print("store cost: " + str(total_cost_store))
                
                if total_cost_pick <= total_cost_store:
                    print("PICK FIRST")
                    rot_time = calculate_time(path1)
                    total_cost += rot_time
                    pick_count += 1
                    total_cost += total_cost_pick

                    current_node = node_pick
                    path1, cost1 = a_star(current_node, 'L')
                    if path1:
                        rot_time = calculate_time(path1)
                        total_cost += rot_time  
                        print("go to L")
                        print("path4: " + str(path1) + str(rot_time))
                        total_cost_pick = sum(graph[path1[i]][path1[i+1]] for i in range(len(path1) - 1))
                    total_cost += total_cost_pick

                    current_node = 'L'
                    print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")

                else:
                    print("STORE FIRST")
                    rot_time = calculate_time(path2)
                    total_cost += rot_time
                    total_cost += total_cost_store 
                    total_time += total_time_store
                    current_node = 'L'
                    print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")


            if store_count == store_cmd and pick_count != pick_cmd:
                print("pick again")
                node_pick = random.choice(list(graph.keys()))
                while node_pick == 'L':
                    node_pick = random.choice(list(graph.keys()))
                path1, cost1 = a_star(current_node, node_pick)
                if path1:
                    rot_time = calculate_time(path1)
                    total_cost += rot_time
                    print("path5: " + str(path1) + str(rot_time))
                    total_cost_pick = sum(graph[path1[i]][path1[i+1]] for i in range(len(path1) - 1))
                total_cost += total_cost_pick

                current_node = node_pick
                path1, cost1 = a_star(current_node, 'L')
                if path1:
                    rot_time = calculate_time(path1)
                    total_cost += rot_time
                    print("go to L")
                    print("path6: " + str(path1) + str(rot_time))
                    total_cost_pick = sum(graph[path1[i]][path1[i+1]] for i in range(len(path1) - 1))

                total_cost += total_cost_pick

                print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")

                
                pick_count += 1

            if store_count != store_cmd and pick_count == pick_cmd:
                node_store = random.choice(list(graph.keys()))
                while node_store == 'L':
                    node_store = random.choice(list(graph.keys()))
                path, cost = a_star('L', node_store)
                if  path:
                    rot_time = calculate_time(path)
                    total_cost += rot_time
                    print("path7: " + str(path) + str(rot_time))
                    total_cost_store = sum(graph[path[i]][path[i+1]] for i in range(len(path) - 1))

                    current_node = node_store
                    total_cost += total_cost_store

                print(" go back to L")
                path, cost = a_star(current_node, 'L')
                if  path:
                    rot_time = calculate_time(path)
                    total_cost += rot_time
                    print("path8: " + str(path) + str(rot_time))
                    total_cost_store = sum(graph[path[i]][path[i+1]] for i in range(len(path) - 1))

                    total_cost += total_cost_store

                    current_node = 'L'
                store_count += 1
                print(f"Total cost over storing commands:{store_count}, picking commands: {pick_count} is: {total_cost}")

        var1_list.append(total_cost)
        var2_list.append(store_cmd)
        var3_list.append(pick_cmd)
        df = pd.DataFrame({'cost': var1_list, 'store': var2_list, 'pick': var3_list})
        full_path = 'a_star_results.csv'
        df.to_csv(full_path, index=False)
        print("CSV created")
        print(str(total_cost))
        
        store_count = 0
        pick_count = 0

        total_cost = 0
        total_cost_store = 0
        total_cost_pick = 0

        current_node = 'L'
