import tkinter as tk
from collections import deque
import heapq

# --- SOCIAL NETWORK DATA ---
users = ['Alice', 'Bob', 'Charlie', 'David', 'Eve', 'Frank', 'Grace']
social_graph = {
    'Alice': {'Bob': 2, 'Charlie': 5},
    'Bob': {'Alice': 2, 'David': 1, 'Eve': 6},
    'Charlie': {'Alice': 5, 'Eve': 2},
    'David': {'Bob': 1, 'Frank': 4},
    'Eve': {'Bob': 6, 'Charlie': 2, 'Frank': 3, 'Grace': 7},
    'Frank': {'David': 4, 'Eve': 3, 'Grace': 1},
    'Grace': {'Eve': 7, 'Frank': 1}
}

pos = {
    'Alice': (100, 250), 'Bob': (250, 100), 'Charlie': (250, 400),
    'David': (450, 100), 'Eve': (450, 400), 'Frank': (650, 250),
    'Grace': (800, 250)
}

class SocialAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("Social Network Graph Engine")
        self.root.geometry("1000x800")
        self.root.configure(bg="#0f172a")

        self.setup_ui()
        self.draw_network()

    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#1e293b", pady=20)
        header.pack(fill="x")
        tk.Label(header, text="SOCIAL NETWORK GRAPH ENGINE", font=("Segoe UI", 18, "bold"), bg="#1e293b", fg="#38bdf8").pack()

        # Canvas
        self.canvas = tk.Canvas(self.root, width=900, height=450, bg="#1e293b", highlightthickness=0)
        self.canvas.pack(pady=20)

        # Output Text (Increased wraplength to prevent cutting off)
        self.output_var = tk.StringVar(value="Select an Analysis Tool below:")
        self.output_label = tk.Label(self.root, textvariable=self.output_var, font=("Consolas", 12), 
                                     bg="#0f172a", fg="#94a3b8", wraplength=900, justify="center")
        self.output_label.pack(pady=10)

        # Buttons
        btn_frame = tk.Frame(self.root, bg="#0f172a")
        btn_frame.pack(side="bottom", pady=40)

        self.create_btn(btn_frame, "BFS: Hops", self.run_bfs, "#0ea5e9").grid(row=0, column=0, padx=10)
        self.create_btn(btn_frame, "DFS: Clusters", self.run_dfs, "#0ea5e9").grid(row=0, column=1, padx=10)
        self.create_btn(btn_frame, "Dijkstra: Viral", self.run_dijkstra, "#8b5cf6").grid(row=0, column=2, padx=10)
        self.create_btn(btn_frame, "Sum of Subsets", self.run_sum_of_subsets, "#f59e0b").grid(row=0, column=3, padx=10)

    def create_btn(self, parent, txt, cmd, col):
        return tk.Button(parent, text=txt, command=cmd, bg=col, fg="white", font=("Arial", 10, "bold"), width=18, relief="flat", pady=8)

    def draw_network(self, highlight_path=[], highlights=[]):
        self.canvas.delete("all")
        
        # Track drawn edges to avoid double lines
        drawn_edges = set()

        # Draw connections
        for u, neighbors in social_graph.items():
            for v, weight in neighbors.items():
                edge = tuple(sorted((u, v)))
                if edge in drawn_edges: continue
                drawn_edges.add(edge)

                x1, y1 = pos[u]
                x2, y2 = pos[v]
                
                # Check if this specific connection is part of the highlighted path
                is_highlighted = False
                if highlight_path:
                    for i in range(len(highlight_path)-1):
                        if (u == highlight_path[i] and v == highlight_path[i+1]) or \
                           (v == highlight_path[i] and u == highlight_path[i+1]):
                            is_highlighted = True

                color = "#fbbf24" if is_highlighted else "#334155"
                width = 3 if is_highlighted else 1
                self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width)
                self.canvas.create_text((x1+x2)/2, (y1+y2)/2 - 10, text=str(weight), fill="#94a3b8", font=("Arial", 10))

        # Draw Users (Nodes)
        for user, (x, y) in pos.items():
            color = "#38bdf8"
            if user in highlights: color = "#f59e0b"
            if user in highlight_path: color = "#fbbf24"
            
            self.canvas.create_oval(x-30, y-30, x+30, y+30, fill=color, outline="white", width=2)
            self.canvas.create_text(x, y, text=user, fill="white", font=("Arial", 10, "bold"))

    def animate(self, path):
        for i in range(len(path) + 1):
            self.root.after(i * 300, lambda p=path[:i]: self.draw_network(highlight_path=p))

    # --- ALGORITHMS ---

    def run_bfs(self):
        queue = deque([['Alice']])
        visited = set()
        while queue:
            path = queue.popleft()
            node = path[-1]
            if node == 'Grace':
                self.output_var.set(f"BFS (Shortest Hops): {' -> '.join(path)}")
                self.animate(path)
                return
            if node not in visited:
                visited.add(node)
                for n in social_graph[node]:
                    queue.append(path + [n])

    def run_dfs(self):
        stack = [['Alice']]
        visited = set()
        while stack:
            path = stack.pop()
            node = path[-1]
            if node == 'Grace':
                self.output_var.set(f"DFS (Connection Trace): {' -> '.join(path)}")
                self.animate(path)
                return
            if node not in visited:
                visited.add(node)
                for n in social_graph[node]:
                    stack.append(path + [n])

    def run_dijkstra(self):
        pq = [(0, 'Alice', ['Alice'])]
        visited = {}
        while pq:
            cost, current, path = heapq.heappop(pq)
            if current in visited and visited[current] <= cost: continue
            visited[current] = cost
            if current == 'Grace':
                self.output_var.set(f"Dijkstra (Viral Path): {' -> '.join(path)} (Total Weight: {cost})")
                self.animate(path)
                return
            for n, w in social_graph[current].items():
                heapq.heappush(pq, (cost + w, n, path + [n]))

    def run_sum_of_subsets(self):
        target = 10
        unique_weights = []
        weight_map = {} # Maps weight to its edge (u, v)

        # Gather unique edge weights
        for u, neighbors in social_graph.items():
            for v, w in neighbors.items():
                edge = tuple(sorted((u, v)))
                if edge not in weight_map:
                    unique_weights.append(w)
                    weight_map[edge] = w

        found_subset = []
        all_edges = list(weight_map.keys())

        def solve(index, current_sum, current_subset):
            if current_sum == target:
                return True
            if index >= len(all_edges) or current_sum > target:
                return False
            
            # Include this edge
            edge = all_edges[index]
            current_subset.append(edge)
            if solve(index + 1, current_sum + weight_map[edge], current_subset):
                return True
            
            # Exclude this edge
            current_subset.pop()
            return solve(index + 1, current_sum, current_subset)

        if solve(0, 0, found_subset):
            involved_nodes = set()
            weights_used = []
            for u, v in found_subset:
                involved_nodes.add(u)
                involved_nodes.add(v)
                weights_used.append(weight_map[(u, v)])
            
            self.output_var.set(f"Subset Found! Weights {weights_used} sum to {target}")
            self.draw_network(highlights=list(involved_nodes))
        else:
            self.output_var.set(f"No subset of weights sums exactly to {target}")
            self.draw_network()

if __name__ == "__main__":
    root = tk.Tk()
    app = SocialAnalyzer(root)
    root.mainloop()