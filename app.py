import streamlit as st
from collections import deque

# This class handles the actual Max Flow logic using Dinic's Algorithm.
# Dinic's is chosen because it's much more efficient than Edmonds-Karp 
# for larger networks due to the Level Graph optimization.
class DinicsOptimizer:
    def __init__(self, capacity_matrix, source, sink):
        self.n = len(capacity_matrix)
        self.graph = [[] for _ in range(self.n)]
        self.level = []
        self.source = source
        self.sink = sink
        
        # Build a residual graph. 
        # For every edge, add a back-edge with 0 capacity 
        # so the algorithm can 'undo' flow if needed.
        for u in range(self.n):
            for v in range(self.n):
                if capacity_matrix[u][v] > 0:
                    # forward edge: [to_node, capacity, reverse_edge_index]
                    forward_idx = len(self.graph[v])
                    backward_idx = len(self.graph[u])
                    self.graph[u].append([v, capacity_matrix[u][v], forward_idx])
                    self.graph[v].append([u, 0, backward_idx])

    def build_level_graph(self):
        # BFS to label nodes with their distance from the source.
        # This prevents us from going in circles or moving backwards.
        self.level = [-1] * self.n
        self.level[self.source] = 0
        queue = deque([self.source])
        
        while queue:
            u = queue.popleft()
            for v, cap, rev_idx in self.graph[u]:
                if cap > 0 and self.level[v] == -1:
                    self.level[v] = self.level[u] + 1
                    queue.append(v)
        
        # If we can't reach the sink, there's no more flow possible.
        return self.level[self.sink] != -1

    def send_flow(self, u, flow, ptr):
        # DFS to push flow through the levels we just built.
        if u == self.sink or flow == 0:
            return flow
        
        # 'ptr' helps avoid re-scanning edges that are already saturated.
        for i in range(ptr[u], len(self.graph[u])):
            ptr[u] = i
            v, cap, rev_idx = self.graph[u][i]
            
            # Only move to the next level in the level graph.
            if self.level[v] == self.level[u] + 1 and cap > 0:
                pushed = self.send_flow(v, min(flow, cap), ptr)
                if pushed > 0:
                    # Update capacities: Subtract from forward, add to backward.
                    self.graph[u][i][1] -= pushed
                    self.graph[v][rev_idx][1] += pushed
                    return pushed
        return 0

    def calculate_max_flow(self):
        max_f = 0
        # While a path exists from source to sink-
        while self.build_level_graph():
            # 'ptr' keeps track of the next edge to explore for each node.
            ptr = [0] * self.n
            while True:
                pushed = self.send_flow(self.source, float('inf'), ptr)
                if pushed == 0:
                    break
                max_f += pushed
        return max_f

# STREAMLIT UI CODE
# Handles the visual interface.

st.set_page_config(page_title="Network Optimizer", layout="centered")

st.title("Intelligent Network Resource Optimizer")
st.markdown("""
This tool uses **Dinic's Algorithm** to calculate the Maximum Flow in a network. 
Useful for bandwidth allocation, logistics, and power grid management.
""")

st.sidebar.header("Network Configuration")
num_nodes = st.sidebar.number_input("Number of Nodes", min_value=2, max_value=20, value=4)
source_node = st.sidebar.number_input("Source Node Index", min_value=0, max_value=num_nodes-1, value=0)
sink_node = st.sidebar.number_input("Sink Node Index", min_value=0, max_value=num_nodes-1, value=num_nodes-1)

# Initialize a matrix in the UI for users to input bandwidth/capacities.
st.subheader("Step 1: Define Edge Capacities (Bandwidth)")
st.write("Enter the capacity between nodes. (0 means no connection)")

# Using a simple grid of inputs for the adjacency matrix.
matrix = []
for i in range(num_nodes):
    cols = st.columns(num_nodes)
    row = []
    for j in range(num_nodes):
        if i == j:
            val = cols[j].number_input(f"{i}→{j}", value=0, disabled=True, key=f"m{i}{j}")
        else:
            val = cols[j].number_input(f"{i}→{j}", min_value=0, value=0, key=f"m{i}{j}")
        row.append(val)
    matrix.append(row)

if st.button("Run Optimization"):
    if source_node == sink_node:
        st.error("Source and Sink cannot be the same!")
    else:
        optimizer = DinicsOptimizer(matrix, source_node, sink_node)
        result = optimizer.calculate_max_flow()
        
        st.success(f"### Optimization Complete!")
        st.metric(label="Maximum Possible Throughput", value=f"{result} Units")
        
        st.info("**Technique used:** Dinic's Algorithm (Level Graphs + Blocking Flows)")