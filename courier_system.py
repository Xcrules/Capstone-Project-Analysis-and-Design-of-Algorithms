import time
import random
import heapq

# ==========================================
# PHASE 1 & 2: DATA STRUCTURES & SORTING
# ==========================================
class Parcel:
    """Represents a parcel with weight, value (priority), and destination."""
    def __init__(self, id, weight, value, destination):
        self.id = id
        self.weight = weight
        self.value = value  
        self.destination = destination

    def __repr__(self):
        return f"P{id(self)}"

def merge_sort(parcels):
    """Sorts parcels in descending order of value/priority using Merge Sort."""
    if len(parcels) <= 1:
        return parcels
    mid = len(parcels) // 2
    left = merge_sort(parcels[:mid])
    right = merge_sort(parcels[mid:])
    return merge(left, right)

def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i].value >= right[j].value: 
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

# ==========================================
# PHASE 2: DYNAMIC PROGRAMMING (KNAPSACK)
# ==========================================
def knapsack_dp(parcels, capacity):
    """0/1 Knapsack using Dynamic Programming."""
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    
    for i in range(1, n + 1):
        for w in range(1, capacity + 1):
            if parcels[i-1].weight <= w:
                dp[i][w] = max(dp[i-1][w], dp[i-1][w - parcels[i-1].weight] + parcels[i-1].value)
            else:
                dp[i][w] = dp[i-1][w]
                
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i-1][w]:
            selected.append(parcels[i-1])
            w -= parcels[i-1].weight
            
    return selected, dp[n][capacity], dp

# ==========================================
# PHASE 3: GRAPH & DIJKSTRA'S ALGORITHM
# ==========================================
class Graph:
    """Represents the road network."""
    def __init__(self, vertices):
        self.vertices = vertices 
        self.adj_matrix = {v: {u: float('inf') for u in vertices} for v in vertices}
        for v in vertices:
            self.adj_matrix[v][v] = 0
            
    def add_edge(self, u, v, weight):
        self.adj_matrix[u][v] = weight
        self.adj_matrix[v][u] = weight 
        
    def dijkstra(self, start):
        """Calculates shortest path from start node to all other nodes."""
        distances = {v: float('inf') for v in self.vertices}
        distances[start] = 0
        pq = [(0, start)] 
        
        while pq:
            curr_dist, curr_node = heapq.heappop(pq)
            if curr_dist > distances[curr_node]:
                continue
            for neighbor, weight in self.adj_matrix[curr_node].items():
                if weight == float('inf'):
                    continue
                distance = curr_dist + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    heapq.heappush(pq, (distance, neighbor))
        return distances

# ==========================================
# PHASE 3: TSP NEAREST NEIGHBOR APPROXIMATION
# ==========================================
def nearest_neighbor_tsp(graph, start_node, destinations):
    """Approximates delivery route using Nearest-Neighbor heuristic."""
    if not destinations:
        return [start_node], 0
        
    unvisited = set(destinations)
    route = [start_node]
    current_node = start_node
    total_distance = 0
    
    relevant_nodes = [start_node] + list(destinations)
    shortest_paths = {node: graph.dijkstra(node) for node in relevant_nodes}
        
    while unvisited:
        nearest = min(unvisited, key=lambda node: shortest_paths[current_node][node])
        min_dist = shortest_paths[current_node][nearest]
            
        route.append(nearest)
        total_distance += min_dist
        current_node = nearest
        unvisited.remove(nearest)
        
    total_distance += shortest_paths[current_node][start_node]
    route.append(start_node)
    
    return route, total_distance

# ==========================================
# MAIN EXECUTION
# ==========================================
def main():
    print("="*70)
    print("PHASE 2: PACKAGE PRIORITIZATION AND BOX FILLING")
    print("="*70)
    
    parcels = [
        Parcel("P1", 10, 60, "C1"), Parcel("P2", 20, 100, "C2"), 
        Parcel("P3", 30, 120, "C1"), Parcel("P4", 15, 80, "C3"),
        Parcel("P5", 25, 90, "C2"), Parcel("P6", 5, 40, "C4")
    ]
    truck_capacity = 50
    
    # 1. Sort Parcels
    sorted_parcels = merge_sort(parcels)
    print(f"\n1. Sorted Parcels (by Priority/Value Descending):")
    for p in sorted_parcels:
        print(f"   {p.id} | Weight: {p.weight} | Value: {p.value} | Dest: {p.destination}")
    
    # 2. Dynamic Programming (Knapsack)
    selected_parcels, max_value, dp_table = knapsack_dp(sorted_parcels, truck_capacity)
    
    print(f"\n2. Truck Capacity: {truck_capacity}")
    print(f"   Selected Parcels for Trip: {[p.id for p in selected_parcels]}")
    print(f"   Total Weight Loaded: {sum(p.weight for p in selected_parcels)}")
    print(f"   Max Priority Value Achieved: {max_value}")
    
    print("\n3. DP Table Evidence (Rows: Items 0 to N, Cols: Capacity 0 to 50):")
    for i, row in enumerate(dp_table):
        print(f"   Item {i}: {row}")
        
    print("\n" + "="*70)
    print("PHASE 3: ROUTE MAKER AND GRAPH PROCESSING")
    print("="*70)
    
    # 3. Build Graph
    nodes = ["Depot", "C1", "C2", "C3", "C4", "Int1", "Int2"]
    graph = Graph(nodes)
    edges = [
        ("Depot", "Int1", 5), ("Depot", "C1", 10), ("Int1", "C2", 8), 
        ("Int1", "Int2", 4), ("C1", "Int2", 6), ("C2", "C3", 7), 
        ("Int2", "C3", 5), ("Int2", "C4", 9), ("C3", "C4", 3)
    ]
    for u, v, w in edges:
        graph.add_edge(u, v, w)
        
    print("\n1. Graph Representation (Adjacency Dictionary with weights):")
    for node, neighbors in graph.adj_matrix.items():
        clean_neighbors = {k: v for k, v in neighbors.items() if v != float('inf') and k != node}
        print(f"   {node}: {clean_neighbors}")
        
    print("\n2. Dijkstra Shortest Path Output (from Depot):")
    depot_distances = graph.dijkstra("Depot")
    clean_distances = {k: v for k, v in depot_distances.items() if v != float('inf')}
    print(f"   {clean_distances}")
        
    destinations = list(set(p.destination for p in selected_parcels))
    
    # 4. TSP
    route, total_dist = nearest_neighbor_tsp(graph, "Depot", destinations)
    
    print(f"\n3. Delivery Destinations: {destinations}")
    print(f"4. Final Optimized Route Sequence: {' -> '.join(route)}")
    print(f"5. Total Route Length Calculation: {total_dist} units")

    print("\n" + "="*70)
    print("PHASE 4: PERFORMANCE TESTING AND OPTIMIZATION")
    print("="*70)
    print("Testing algorithm scalability with increasing input sizes...\n")
    
    sizes = [20, 50, 100, 200]
    print(f"{'Parcels':<10} | {'Sort (s)':<12} | {'DP (s)':<12} | {'Graph/TSP (s)':<15}")
    print("-" * 60)
    
    for n in sizes:
        test_parcels = [Parcel(f"P{i}", random.randint(5, 30), random.randint(10, 100), f"C{random.randint(1, n//5)}") for i in range(n)]
        capacity = n * 10
        
        nodes = ["Depot"] + [f"C{i}" for i in range(1, n//5 + 1)] + [f"Int{i}" for i in range(n//5)]
        test_graph = Graph(nodes)
        for i in range(len(nodes)):
            for j in range(i+1, len(nodes)):
                if random.random() < 0.3: 
                    test_graph.add_edge(nodes[i], nodes[j], random.randint(1, 20))
                    
        destinations = list(set(p.destination for p in test_parcels))
        
        t0 = time.time()
        sorted_p = merge_sort(test_parcels)
        t1 = time.time()
        selected_p, _, _ = knapsack_dp(sorted_p, capacity)
        t2 = time.time()
        route, dist = nearest_neighbor_tsp(test_graph, "Depot", destinations)
        t3 = time.time()
        
        print(f"{n:<10} | {t1-t0:<12.6f} | {t2-t1:<12.6f} | {t3-t2:<15.6f}")
        
    print("\n* Optimization Note: DP is pseudo-polynomial O(N*W). TSP is O(V^2).")
    print("* Future improvement: Use A* for graph processing or 2-Opt for TSP refinement.")

if __name__ == "__main__":
    main()