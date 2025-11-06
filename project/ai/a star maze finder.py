import tkinter as tk
from tkinter import ttk, messagebox
from queue import PriorityQueue
import time
import random

# ---------------- CONFIG & PALETTE ----------------
ROWS = 25
COLS = 25
CELL_SIZE = 25
WINDOW_WIDTH = COLS * CELL_SIZE
WINDOW_HEIGHT = ROWS * CELL_SIZE

COLOR = {
    "DARK_BG": "#1D2330",     # Main background
    "CONTROL_BG": "#2E3B4E",  # Control panel background
    "TEXT": "#F8FAFC",        # Text color
    "START": "#6EE7B7",       # Start Node (Green)
    "GOAL": "#F43F5E",        # Goal Node (Red)
    "BARRIER": "#334155",     # Walls (Dark Gray)
    "EXPLORED": "#7C3AED",    # Visited Nodes (Purple)
    "PATH_FINAL": "#FACC15",  # Final Path (Yellow)
    "DEFAULT": "#1E293B",     # Default Grid Color
    "GRID_LINE": "#293145",   # Grid lines
}

class AStarMazeSolver:
    def __init__(self, root):
        self.root = root
        self.root.title("A* Visual Maze Solver")
        self.root.config(bg=COLOR["DARK_BG"])
        
        # Grid state
        self.grid = []
        self.start = (4, 4)
        self.goal = (ROWS - 5, COLS - 5)
        self.barriers = set()
        self.current_mode = "DRAW_BARRIER" 

        self.configure_styles()
        self.build_ui()
        self.initialize_grid()
        
        # Bind mouse events
        self.canvas.bind("<Button-1>", self.handle_click)
        self.canvas.bind("<B1-Motion>", self.handle_drag)

    def configure_styles(self):
        """Sets up a sleek dark theme using ttk.Style."""
        style = ttk.Style()
        style.theme_use('default') 
        
        style.configure("TLabel", background=COLOR["CONTROL_BG"], foreground=COLOR["TEXT"], padding=5)
        
        # Style for the main action button
        style.configure("Solve.TButton", font=("Arial", 12, "bold"), background=COLOR["PATH_FINAL"], 
                        foreground="black", relief="flat", borderwidth=0, padding=[15, 5]) 
        
        # Style for mode buttons
        style.configure("Mode.TButton", font=("Arial", 10), background=COLOR["CONTROL_BG"], 
                        foreground=COLOR["TEXT"], relief="flat", borderwidth=1, padding=[8, 5])
        
        # Style for the ACTIVE mode button
        style.configure("Active.Mode.TButton", font=("Arial", 10, "bold"), background=COLOR["START"], 
                        foreground="black", relief="sunken", borderwidth=1, padding=[8, 5])

    def build_ui(self):
        """Constructs the main Tkinter layout."""
        
        # Title
        header = tk.Label(self.root, text="A* Visual Maze Solver",
                          font=("Arial", 16, "bold"), bg=COLOR["DARK_BG"], fg=COLOR["TEXT"])
        header.pack(pady=10)

        # Main Canvas
        self.canvas = tk.Canvas(self.root, width=WINDOW_WIDTH, height=WINDOW_HEIGHT, 
                                bg=COLOR["DARK_BG"], highlightthickness=0)
        self.canvas.pack()

        # Control Panel Frame
        control_frame = tk.Frame(self.root, bg=COLOR["CONTROL_BG"], padx=15, pady=10, bd=0)
        control_frame.pack(pady=15)
        
        # --- Mode Controls (Left) ---
        mode_frame = tk.Frame(control_frame, bg=COLOR["CONTROL_BG"])
        mode_frame.pack(side="left", padx=15)
        
        ttk.Label(mode_frame, text="Click Mode:", font=("Arial", 10, "bold"), 
                  background=COLOR["CONTROL_BG"]).pack(side="left", padx=5)
        
        self.btn_draw = ttk.Button(mode_frame, text="Draw Walls", command=lambda: self.set_mode("DRAW_BARRIER"), 
                                   style="Mode.TButton")
        self.btn_draw.pack(side="left", padx=5)
        
        self.btn_start = ttk.Button(mode_frame, text="Set Start", command=lambda: self.set_mode("SET_START"), 
                                   style="Mode.TButton")
        self.btn_start.pack(side="left", padx=5)

        self.btn_goal = ttk.Button(mode_frame, text="Set Goal", command=lambda: self.set_mode("SET_GOAL"), 
                                   style="Mode.TButton")
        self.btn_goal.pack(side="left", padx=5)
        
        self.update_mode_buttons()

        # --- Action Buttons (Right) ---
        ttk.Button(control_frame, text="SOLVE MAZE (Run A*)", command=self.visualize_solve, 
                   style="Solve.TButton").pack(side="right", padx=15)

        ttk.Button(control_frame, text="Reset Grid", command=self.initialize_grid, 
                   style="Mode.TButton").pack(side="right", padx=15)
        
        # Status Label
        self.status_label = tk.Label(self.root, text="Mode: Draw Walls. Click/Drag to create your maze.", 
                                      font=("Arial", 12), bg=COLOR["DARK_BG"], fg=COLOR["TEXT"])
        self.status_label.pack(pady=5)


    # ---------------- GRID & INTERACTION ----------------
    def initialize_grid(self):
        """Draws the initial grid and initial points."""
        self.canvas.delete("all")
        self.grid = []
        self.barriers = set()
        
        for r in range(ROWS):
            row = []
            for c in range(COLS):
                x1, y1 = c * CELL_SIZE, r * CELL_SIZE
                x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, outline=COLOR["GRID_LINE"], fill=COLOR["DEFAULT"])
                row.append(rect)
            self.grid.append(row)

        self.draw_fixed_points()
        self.status_label.config(text="Grid Ready. Design your maze and click SOLVE!")
        self.set_mode("DRAW_BARRIER")

    def draw_fixed_points(self):
        """Ensures Start, Goal, and Barriers are colored correctly."""
        # Reset all to default first (excluding barriers)
        for r in range(ROWS):
            for c in range(COLS):
                cell = (r, c)
                if cell not in self.barriers:
                    self.canvas.itemconfig(self.grid[r][c], fill=COLOR["DEFAULT"])
                else:
                    self.canvas.itemconfig(self.grid[r][c], fill=COLOR["BARRIER"])

        # Draw S/G over top
        self.canvas.itemconfig(self.grid[self.start[0]][self.start[1]], fill=COLOR["START"])
        self.canvas.itemconfig(self.grid[self.goal[0]][self.goal[1]], fill=COLOR["GOAL"])
        
    def set_mode(self, mode):
        """Sets the current mouse interaction mode and updates buttons."""
        self.current_mode = mode
        self.update_mode_buttons()

    def update_mode_buttons(self):
        """Highlights the active mode button by changing its style."""
        for btn, mode in [(self.btn_draw, "DRAW_BARRIER"), (self.btn_start, "SET_START"), (self.btn_goal, "SET_GOAL")]:
            if self.current_mode == mode:
                btn.config(style="Active.Mode.TButton")
            else:
                btn.config(style="Mode.TButton")

    def get_cell(self, x, y):
        """Converts pixel coordinates to grid (row, col) coordinates."""
        r = int(y // CELL_SIZE)
        c = int(x // CELL_SIZE)
        if 0 <= r < ROWS and 0 <= c < COLS:
            return r, c
        return None

    def handle_click(self, event):
        """Handles single click based on the current mode."""
        cell = self.get_cell(event.x, event.y)
        if not cell: return
        
        # Clear any previous solution path
        self.draw_fixed_points()

        if self.current_mode == "SET_START":
            self.barriers.discard(cell)
            self.start = cell
            self.draw_fixed_points()
            
        elif self.current_mode == "SET_GOAL":
            self.barriers.discard(cell)
            self.goal = cell
            self.draw_fixed_points()
            
        elif self.current_mode == "DRAW_BARRIER":
            if cell in [self.start, self.goal]: return
            
            if cell in self.barriers:
                self.barriers.remove(cell)
            else:
                self.barriers.add(cell)
            self.draw_fixed_points()

    def handle_drag(self, event):
        """Handles drag action to paint barriers."""
        if self.current_mode != "DRAW_BARRIER": return
        
        cell = self.get_cell(event.x, event.y)
        if cell and cell not in [self.start, self.goal] and cell not in self.barriers:
            self.barriers.add(cell)
            self.draw_fixed_points()
            self.root.update_idletasks()


    # ---------------- A* ALGORITHM CORE ----------------
    def heuristic(self, a, b):
        """Manhattan distance heuristic."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def get_neighbors(self, node):
        """Returns valid non-barrier neighbors."""
        r, c = node
        directions = [(0,1),(1,0),(-1,0),(0,-1)]
        result = []
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            neighbor = (nr, nc)
            if 0 <= nr < ROWS and 0 <= nc < COLS and neighbor not in self.barriers:
                result.append(neighbor)
        return result

    def a_star(self, start, goal):
        """A* implementation with unit cost (1)."""
        pq = PriorityQueue()
        pq.put((0, start))
        came_from = {start: None}
        g_score = {start: 0} 

        while not pq.empty():
            _, current = pq.get()

            if current == goal:
                break

            for neighbor in self.get_neighbors(current):
                # Unit cost is 1
                tentative_g = g_score[current] + 1 
                
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self.heuristic(neighbor, goal)
                    pq.put((f_score, neighbor))
                    came_from[neighbor] = current

                    # Visualization of exploration
                    if neighbor not in [start, goal]:
                        self.canvas.itemconfig(self.grid[neighbor[0]][neighbor[1]], fill=COLOR["EXPLORED"])
                        self.root.update()
                        time.sleep(0.005)
        
        # Reconstruct path
        path = []
        node = goal
        if node in came_from:
            distance = g_score[goal]
            while node != start:
                path.append(node)
                node = came_from[node]
            path.reverse()
            return path, distance
        
        return [], float('inf')

    # ---------------- VISUALIZATION ----------------
    def visualize_solve(self):
        """Runs the A* algorithm and visualizes the path."""
        
        # 1. Reset colors to show a fresh search
        self.draw_fixed_points()

        self.status_label.config(text="Searching for shortest path...", fg=COLOR["PATH_FINAL"])
        self.root.update()

        path, distance = self.a_star(self.start, self.goal)
        
        if not path:
            self.status_label.config(text="PATH NOT FOUND! The goal is blocked or unreachable.", fg=COLOR["GOAL"])
        else:
            # 2. Draw final path
            for (r, c) in path:
                if (r, c) not in [self.start, self.goal]:
                    self.canvas.itemconfig(self.grid[r][c], fill=COLOR["PATH_FINAL"])
                    self.root.update()
                    time.sleep(0.05)

            self.status_label.config(text=f"SOLUTION FOUND! Shortest distance: {distance} units.", fg=COLOR["START"])
            
        self.draw_fixed_points()


# ---------------- MAIN EXECUTION ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = AStarMazeSolver(root)
    root.mainloop()