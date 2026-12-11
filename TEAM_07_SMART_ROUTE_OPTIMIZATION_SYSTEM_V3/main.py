import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import heapq
import math

# -----------------------------
# SMART ROUTE OPTIMIZATION SYSTEM - V3
# A* routing with simulated traffic-aware edge costs.
# -----------------------------

LOCATIONS = {
    'Chennai': (80, 80),
    'Guindy': (210, 150),
    'T Nagar': (360, 100),
    'Adyar': (500, 190),
    'Velachery': (350, 300),
    'Tambaram': (150, 390),
    'Porur': (40, 260),
    'Anna Nagar': (510, 70),
}

# distance in km, traffic condition
ROADS = [
    ('Chennai', 'Guindy', 8, 'Medium'),
    ('Chennai', 'Porur', 11, 'Low'),
    ('Guindy', 'T Nagar', 6, 'High'),
    ('Guindy', 'Velachery', 9, 'Low'),
    ('T Nagar', 'Adyar', 7, 'Medium'),
    ('T Nagar', 'Anna Nagar', 8, 'Low'),
    ('Adyar', 'Velachery', 6, 'Low'),
    ('Velachery', 'Tambaram', 12, 'High'),
    ('Velachery', 'Porur', 10, 'Medium'),
    ('Porur', 'Tambaram', 15, 'Low'),
    ('Anna Nagar', 'Adyar', 13, 'High'),
]

TRAFFIC_FACTOR = {
    'Low': 1.00,
    'Medium': 1.25,
    'High': 1.60,
}

TRAFFIC_SYMBOL = {
    'Low': 'LOW',
    'Medium': 'MEDIUM',
    'High': 'HIGH',
}


def build_graph():
    graph = nx.Graph()
    for node, position in LOCATIONS.items():
        graph.add_node(node, pos=position)

    for a, b, distance, traffic in ROADS:
        factor = TRAFFIC_FACTOR[traffic]
        effective_cost = distance * factor
        graph.add_edge(
            a,
            b,
            distance=distance,
            traffic=traffic,
            factor=factor,
            weight=effective_cost,
        )
    return graph


G = build_graph()

# Build an admissible geometric scale for the traffic-aware A* heuristic.
# It converts the drawing's pixel distances into a conservative lower bound
# for kilometres, then applies the minimum traffic factor (1.0).
_ratio_values = []
for a, b, distance, _traffic in ROADS:
    x1, y1 = LOCATIONS[a]
    x2, y2 = LOCATIONS[b]
    pixel_distance = math.hypot(x2 - x1, y2 - y1)
    if pixel_distance:
        _ratio_values.append(distance / pixel_distance)
PIXEL_TO_KM = min(_ratio_values)


def heuristic(node, goal):
    x1, y1 = LOCATIONS[node]
    x2, y2 = LOCATIONS[goal]
    return math.hypot(x2 - x1, y2 - y1) * PIXEL_TO_KM


def a_star(source, goal):
    open_heap = []
    heapq.heappush(open_heap, (heuristic(source, goal), 0.0, source))
    came_from = {}
    g_score = {source: 0.0}
    explored = set()

    while open_heap:
        _f, current_cost, current = heapq.heappop(open_heap)
        if current in explored:
            continue
        explored.add(current)

        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return path, current_cost, len(explored)

        for neighbor in G.neighbors(current):
            edge = G[current][neighbor]
            tentative = current_cost + edge['weight']
            if tentative < g_score.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_score[neighbor] = tentative
                f_score = tentative + heuristic(neighbor, goal)
                heapq.heappush(open_heap, (f_score, tentative, neighbor))

    return None, None, len(explored)


def route_details(path):
    total_distance = 0.0
    weighted_cost = 0.0
    traffic_counts = {'Low': 0, 'Medium': 0, 'High': 0}
    segments = []

    for a, b in zip(path, path[1:]):
        edge = G[a][b]
        total_distance += edge['distance']
        weighted_cost += edge['weight']
        traffic_counts[edge['traffic']] += 1
        segments.append(f"{a} -> {b}: {edge['distance']} km | {TRAFFIC_SYMBOL[edge['traffic']]} traffic")

    if traffic_counts['High']:
        traffic_summary = 'High traffic present'
    elif traffic_counts['Medium']:
        traffic_summary = 'Medium traffic present'
    else:
        traffic_summary = 'Low traffic route'

    return total_distance, weighted_cost, traffic_summary, segments


class RouteApp:
    def __init__(self, root):
        self.root = root
        self.root.title('TEAM 07 | Smart Route Optimization System - V3')
        self.root.geometry('1080x720')
        self.root.minsize(920, 650)

        self.source_var = tk.StringVar(value='Chennai')
        self.destination_var = tk.StringVar(value='T Nagar')
        self.route_var = tk.StringVar(value='Select locations and click FIND BEST ROUTE')
        self.distance_var = tk.StringVar(value='-')
        self.nodes_var = tk.StringVar(value='-')
        self.traffic_var = tk.StringVar(value='-')
        self.notes_var = tk.StringVar(value='Traffic-aware A* is ready.')

        self._build_ui()
        self._draw_graph()

    def _build_ui(self):
        self.root.configure(bg='#f4f6f8')

        header = tk.Frame(self.root, bg='#17212b', height=76)
        header.pack(fill='x')
        header.pack_propagate(False)
        tk.Label(
            header,
            text='SMART ROUTE OPTIMIZATION SYSTEM',
            font=('Segoe UI', 22, 'bold'),
            fg='white', bg='#17212b'
        ).pack(anchor='w', padx=28, pady=(13, 0))
        tk.Label(
            header,
            text='TEAM 07  •  V3  •  A* + traffic-aware route cost',
            font=('Segoe UI', 10),
            fg='#cbd5df', bg='#17212b'
        ).pack(anchor='w', padx=30)

        controls = tk.Frame(self.root, bg='#f4f6f8')
        controls.pack(fill='x', padx=24, pady=18)

        self._location_card(controls, 'SOURCE', self.source_var, 0)
        self._location_card(controls, 'DESTINATION', self.destination_var, 1)

        button_frame = tk.Frame(controls, bg='#f4f6f8')
        button_frame.grid(row=0, column=2, rowspan=2, padx=(18, 0), sticky='nsew')
        tk.Button(
            button_frame, text='FIND BEST ROUTE', command=self.find_route,
            font=('Segoe UI', 11, 'bold'), bg='#1f6feb', fg='white',
            activebackground='#1557b0', activeforeground='white',
            relief='flat', padx=20, pady=11, cursor='hand2'
        ).pack(fill='x', pady=(3, 7))
        tk.Button(
            button_frame, text='RESET', command=self.reset,
            font=('Segoe UI', 10, 'bold'), bg='#e5e7eb', fg='#17212b',
            relief='flat', padx=20, pady=8, cursor='hand2'
        ).pack(fill='x')

        controls.columnconfigure(0, weight=1)
        controls.columnconfigure(1, weight=1)

        stats = tk.Frame(self.root, bg='#f4f6f8')
        stats.pack(fill='x', padx=24, pady=(0, 14))
        self._stat_card(stats, 'BEST ROUTE', self.route_var, 0, wide=True)
        self._stat_card(stats, 'TOTAL DISTANCE (KM)', self.distance_var, 1)
        self._stat_card(stats, 'NODES EXPLORED', self.nodes_var, 2)
        self._stat_card(stats, 'TRAFFIC', self.traffic_var, 3)
        for i in range(4):
            stats.columnconfigure(i, weight=1)

        content = tk.Frame(self.root, bg='#f4f6f8')
        content.pack(fill='both', expand=True, padx=24, pady=(0, 14))

        graph_box = tk.Frame(content, bg='white', bd=0, highlightthickness=1, highlightbackground='#d9dee5')
        graph_box.pack(side='left', fill='both', expand=True)
        tk.Label(graph_box, text='ROUTE MAP', font=('Segoe UI', 11, 'bold'), bg='white', fg='#17212b').pack(anchor='w', padx=14, pady=(10, 0))
        self.canvas = tk.Canvas(graph_box, bg='white', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True, padx=10, pady=8)
        self.canvas.bind('<Configure>', lambda _event: self._draw_graph())

        side = tk.Frame(content, bg='white', width=280, bd=0, highlightthickness=1, highlightbackground='#d9dee5')
        side.pack(side='right', fill='y', padx=(14, 0))
        side.pack_propagate(False)
        tk.Label(side, text='NOTES', font=('Segoe UI', 11, 'bold'), bg='white', fg='#17212b').pack(anchor='w', padx=16, pady=(16, 7))
        self.notes_label = tk.Label(side, textvariable=self.notes_var, font=('Segoe UI', 10), bg='white', fg='#4b5563', justify='left', wraplength=240)
        self.notes_label.pack(anchor='w', padx=16)

        tk.Label(side, text='TRAFFIC LEGEND', font=('Segoe UI', 10, 'bold'), bg='white', fg='#17212b').pack(anchor='w', padx=16, pady=(28, 8))
        for text in ('LOW', 'MEDIUM', 'HIGH'):
            tk.Label(side, text=f'• {text}', font=('Segoe UI', 9), bg='white', fg='#4b5563').pack(anchor='w', padx=20, pady=2)

        footer = tk.Label(self.root, text='Algorithm: A* Search   |   Graph: NetworkX   |   Priority Queue: heapq   |   GUI: Tkinter', font=('Segoe UI', 9), bg='#f4f6f8', fg='#6b7280')
        footer.pack(pady=(0, 10))

    def _location_card(self, parent, label, variable, column):
        frame = tk.Frame(parent, bg='white', highlightthickness=1, highlightbackground='#d9dee5')
        frame.grid(row=0, column=column, sticky='ew', padx=(0 if column == 0 else 10, 0))
        tk.Label(frame, text=label, font=('Segoe UI', 8, 'bold'), bg='white', fg='#6b7280').pack(anchor='w', padx=14, pady=(8, 0))
        combo = ttk.Combobox(frame, textvariable=variable, values=list(LOCATIONS.keys()), state='readonly', font=('Segoe UI', 10))
        combo.pack(fill='x', padx=12, pady=(3, 11))

    def _stat_card(self, parent, title, variable, column, wide=False):
        frame = tk.Frame(parent, bg='white', highlightthickness=1, highlightbackground='#d9dee5')
        frame.grid(row=0, column=column, sticky='nsew', padx=(0, 10 if column < 3 else 0))
        tk.Label(frame, text=title, font=('Segoe UI', 8, 'bold'), bg='white', fg='#6b7280').pack(anchor='w', padx=13, pady=(9, 2))
        tk.Label(frame, textvariable=variable, font=('Segoe UI', 10 if wide else 16, 'bold'), bg='white', fg='#17212b', wraplength=300 if wide else 150, justify='left').pack(anchor='w', padx=13, pady=(0, 10))

    def _draw_graph(self, path=None, source=None, destination=None):
        if not hasattr(self, 'canvas'):
            return
        self.canvas.delete('all')
        width = max(self.canvas.winfo_width(), 600)
        height = max(self.canvas.winfo_height(), 360)
        xs = [p[0] for p in LOCATIONS.values()]
        ys = [p[1] for p in LOCATIONS.values()]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        pad = 55

        def point(name):
            x, y = LOCATIONS[name]
            sx = pad + (x - min_x) / (max_x - min_x) * (width - 2 * pad)
            sy = pad + (y - min_y) / (max_y - min_y) * (height - 2 * pad)
            return sx, sy

        path_edges = set()
        if path:
            path_edges = {frozenset((a, b)) for a, b in zip(path, path[1:])}

        for a, b, distance, traffic in ROADS:
            x1, y1 = point(a)
            x2, y2 = point(b)
            edge = frozenset((a, b))
            if edge in path_edges:
                line_width = 5
            else:
                line_width = 2
            self.canvas.create_line(x1, y1, x2, y2, fill='#b8c1cc', width=line_width)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.canvas.create_text(mx, my - 8, text=f'{distance} km', fill='#7a8490', font=('Segoe UI', 8))
            self.canvas.create_text(mx, my + 7, text=TRAFFIC_SYMBOL[traffic], fill='#7a8490', font=('Segoe UI', 7, 'bold'))

        for name in LOCATIONS:
            x, y = point(name)
            radius = 11
            self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill='#ffffff', outline='#17212b', width=2)
            if name == source:
                self.canvas.create_oval(x-7, y-7, x+7, y+7, fill='#22c55e', outline='')
            elif name == destination:
                self.canvas.create_oval(x-7, y-7, x+7, y+7, fill='#ef4444', outline='')
            self.canvas.create_text(x, y + 23, text=name, fill='#17212b', font=('Segoe UI', 9, 'bold'))

        if path:
            for a, b in zip(path, path[1:]):
                x1, y1 = point(a)
                x2, y2 = point(b)
                self.canvas.create_line(x1, y1, x2, y2, fill='#1f6feb', width=6)

    def find_route(self):
        source = self.source_var.get()
        destination = self.destination_var.get()
        if source == destination:
            messagebox.showwarning('Invalid Selection', 'Source and destination must be different.')
            return

        path, _cost, explored = a_star(source, destination)
        if not path:
            messagebox.showerror('No Route', 'No route was found between the selected locations.')
            return

        distance, weighted_cost, traffic_summary, segments = route_details(path)
        self.route_var.set(' → '.join(path))
        self.distance_var.set(f'{distance:.1f}')
        self.nodes_var.set(str(explored))
        self.traffic_var.set(traffic_summary)
        self.notes_var.set(
            f'Traffic-aware cost: {weighted_cost:.1f}\n'
            f'Route contains {len(path) - 1} road segment(s).\n\n' + '\n'.join(segments)
        )
        self._draw_graph(path=path, source=source, destination=destination)

    def reset(self):
        self.source_var.set('Chennai')
        self.destination_var.set('T Nagar')
        self.route_var.set('Select locations and click FIND BEST ROUTE')
        self.distance_var.set('-')
        self.nodes_var.set('-')
        self.traffic_var.set('-')
        self.notes_var.set('Traffic-aware A* is ready.')
        self._draw_graph()


if __name__ == '__main__':
    root = tk.Tk()
    app = RouteApp(root)
    root.mainloop()
