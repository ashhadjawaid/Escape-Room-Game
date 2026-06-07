import tkinter as tk
from tkinter import messagebox, ttk
import random
import math
import winsound

# Helper to play winsound safely
def play_sound(sound_type):
    try:
        if sound_type == "tick":
            winsound.Beep(2000, 30)
        elif sound_type == "tock":
            winsound.Beep(1800, 30)
        elif sound_type == "success":
            winsound.Beep(1200, 80)
            winsound.Beep(1600, 80)
            winsound.Beep(2000, 120)
        elif sound_type == "fail":
            winsound.Beep(600, 250)
        elif sound_type == "click":
            winsound.Beep(1500, 40)
        elif sound_type == "wire_connect":
            winsound.Beep(1400, 80)
        elif sound_type == "laser":
            winsound.Beep(1700, 50)
    except Exception:
        pass  # Fail silently if sound is not supported (e.g. running in environment without speaker)

class PuzzleDialog(tk.Toplevel):
    def __init__(self, parent, title, on_success):
        super().__init__(parent)
        self.title(title)
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        self.on_success = on_success
        self.parent = parent
        
        # Center the window relative to parent
        self.geometry("+{}+{}".format(parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # Apply dark theme style
        self.configure(bg="#1e1e1e")
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Global hint button at the bottom
        self.btn_hint = tk.Button(self, text="💡 [ REVEAL ANSWER / HINT ]", font=("Consolas", 10, "bold"),
                                  bg="#d946ef", fg="#ffffff", activebackground="#f472b6", activeforeground="#ffffff",
                                  command=self.show_hint, pady=4)
        self.btn_hint.pack(side=tk.BOTTOM, pady=10)
        
    def on_close(self):
        self.grab_release()
        self.destroy()
        
    def solve(self):
        play_sound("success")
        self.on_success()
        self.on_close()

    def get_hint(self):
        return "Solve the puzzle to proceed."

    def show_hint(self):
        play_sound("click")
        hint_text = self.get_hint()
        messagebox.showinfo("Hint / Solution", hint_text, parent=self)

class BookShelfPuzzle(PuzzleDialog):
    def __init__(self, parent, on_success):
        super().__init__(parent, "Restoring the Library", on_success)
        
        # Explanation Label
        lbl = tk.Label(self, text="From the cold depths of blue to the warm peak of red,\nsort the books from cool to warm to reveal what lies ahead.",
                       fg="#d4af37", bg="#1e1e1e", font=("Consolas", 11, "bold"), pady=10)
        lbl.pack()
        
        # Canvas
        self.canvas = tk.Canvas(self, width=550, height=350, bg="#2d2d2d", highlightthickness=2, highlightbackground="#d4af37")
        self.canvas.pack(padx=20, pady=10)
        
        # Book parameters: (Color Name, Hex Color, Target Position (0-5))
        # Warm to Cool Order: Red (warmest) -> Orange -> Yellow -> Green -> Cyan -> Blue (coolest)
        # The clue says: "From the cold depths of blue to the warm peak of red, sort from cool to warm"
        # Cool to Warm order: Blue, Cyan, Green, Yellow, Orange, Red
        self.target_colors = ["#4361ee", "#4cc9f0", "#4ade80", "#fbbf24", "#f97316", "#ef4444"]
        self.book_data = [
            {"name": "Vortex", "color": "#4361ee", "height": 220, "label": "B"}, # Blue
            {"name": "Ice", "color": "#4cc9f0", "height": 200, "label": "O"},    # Cyan
            {"name": "Earth", "color": "#4ade80", "height": 180, "label": "O"},  # Green
            {"name": "Sun", "color": "#fbbf24", "height": 160, "label": "K"},    # Yellow
            {"name": "Embers", "color": "#f97316", "height": 140, "label": "S"}, # Orange
            {"name": "Blaze", "color": "#ef4444", "height": 120, "label": "!"}   # Red
        ]
        
        # Shuffle books until they are NOT in the correct target order
        while True:
            random.shuffle(self.book_data)
            if [b["color"] for b in self.book_data] != self.target_colors:
                break
                
        self.selected_index = None
        self.draw_shelf()
        
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
    def draw_shelf(self):
        self.canvas.delete("all")
        
        # Draw wooden shelf background line
        self.canvas.create_rectangle(20, 280, 530, 310, fill="#5c3a21", outline="#3e251c", width=2)
        
        # Draw books
        for idx, book in enumerate(self.book_data):
            x1 = 50 + idx * 80
            y1 = 280 - book["height"]
            x2 = x1 + 65
            y2 = 280
            
            # Highlight border if selected
            outline_color = "#e2e8f0"
            width = 1
            if idx == self.selected_index:
                outline_color = "#eab308"
                width = 3
                
            # Draw book spine rectangle
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=book["color"], outline=outline_color, width=width)
            
            # Gold spine accents
            self.canvas.create_line(x1 + 5, y1 + 15, x2 - 5, y1 + 15, fill="#d4af37", width=2)
            self.canvas.create_line(x1 + 5, y2 - 15, x2 - 5, y2 - 15, fill="#d4af37", width=2)
            
            # Book Title / Label
            self.canvas.create_text(x1 + 32, y1 + book["height"]//2, text=book["name"],
                                    fill="#ffffff" if book["color"] != "#fbbf24" else "#1e1e1e",
                                    font=("Consolas", 10, "bold"), angle=90)
            
            # Spine single letter
            self.canvas.create_text(x1 + 32, y1 + 35, text=book["label"],
                                    fill="#ffffff" if book["color"] != "#fbbf24" else "#1e1e1e",
                                    font=("Courier", 14, "bold"))
            
    def on_canvas_click(self, event):
        x, y = event.x, event.y
        # Determine if clicked on a book
        clicked_idx = None
        for idx in range(len(self.book_data)):
            x1 = 50 + idx * 80
            book = self.book_data[idx]
            y1 = 280 - book["height"]
            if x1 <= x <= x1 + 65 and y1 <= y <= 280:
                clicked_idx = idx
                break
                
        if clicked_idx is not None:
            play_sound("click")
            if self.selected_index is None:
                self.selected_index = clicked_idx
            elif self.selected_index == clicked_idx:
                self.selected_index = None
            else:
                # Swap books
                self.book_data[self.selected_index], self.book_data[clicked_idx] = \
                    self.book_data[clicked_idx], self.book_data[self.selected_index]
                self.selected_index = None
                
            self.draw_shelf()
            self.check_victory()
            
    def check_victory(self):
        current_colors = [b["color"] for b in self.book_data]
        if current_colors == self.target_colors:
            self.canvas.create_text(275, 150, text="SECRET COMPARTMENT CLICKED OPEN!", 
                                    fill="#4ade80", font=("Consolas", 14, "bold"))
            self.update()
            self.after(1200)
            self.solve()

    def get_hint(self):
        return "Rearrange the books in this color order from Left to Right:\n" \
               "Blue ➔ Cyan ➔ Green ➔ Yellow ➔ Orange ➔ Red.\n\n" \
               "Spine letters will read 'B-O-O-K-S-!' when correct."

class SafeDialPuzzle(PuzzleDialog):
    def __init__(self, parent, on_success):
        super().__init__(parent, "Deciphering the Safe Lock", on_success)
        
        # Clue summary label
        lbl = tk.Label(self, text="Rotate the safe dial to input the 3 tumbler combinations:\nCombination: [ Right 30 ] -> [ Left 15 ] -> [ Right 45 ]",
                       fg="#e2e8f0", bg="#1e1e1e", font=("Consolas", 10, "bold"), pady=10)
        lbl.pack()
        
        # Status indicators
        self.indicator_frame = tk.Frame(self, bg="#1e1e1e")
        self.indicator_frame.pack(pady=5)
        
        self.locks = [False, False, False]
        self.lock_labels = []
        for i in range(3):
            lbl_ind = tk.Label(self.indicator_frame, text=f"Tumbler {i+1}: 🔴", fg="#ef4444", bg="#1e1e1e", font=("Consolas", 11, "bold"), padx=10)
            lbl_ind.pack(side=tk.LEFT)
            self.lock_labels.append(lbl_ind)
            
        # Canvas
        self.canvas = tk.Canvas(self, width=350, height=350, bg="#242526", highlightthickness=1, highlightbackground="#444")
        self.canvas.pack(padx=20, pady=10)
        
        self.dial_val = 0
        self.target_combo = [30, 15, 45]
        self.current_stage = 0
        
        # Input Controls Frame
        ctrl_frame = tk.Frame(self, bg="#1e1e1e")
        ctrl_frame.pack(pady=15)
        
        btn_left = tk.Button(ctrl_frame, text="◀ Turn Left (-1)", font=("Consolas", 10, "bold"),
                             bg="#3a3b3c", fg="#fff", activebackground="#4e4f50", activeforeground="#fff",
                             command=lambda: self.rotate_dial(-1), padx=10)
        btn_left.grid(row=0, column=0, padx=10)
        
        btn_click = tk.Button(ctrl_frame, text="[ ENGAGE TUMBLER ]", font=("Consolas", 10, "bold"),
                              bg="#d4af37", fg="#1e1e1e", activebackground="#f4cf57", activeforeground="#1e1e1e",
                              command=self.engage_tumbler, padx=10)
        btn_click.grid(row=0, column=1, padx=10)
        
        btn_right = tk.Button(ctrl_frame, text="Turn Right (+1) ▶", font=("Consolas", 10, "bold"),
                              bg="#3a3b3c", fg="#fff", activebackground="#4e4f50", activeforeground="#fff",
                              command=lambda: self.rotate_dial(1), padx=10)
        btn_right.grid(row=0, column=2, padx=10)
        
        self.draw_dial()
        
    def rotate_dial(self, delta):
        self.dial_val = (self.dial_val + delta) % 50
        play_sound("tick")
        self.draw_dial()
        
    def draw_dial(self):
        self.canvas.delete("all")
        cx, cy = 175, 175
        r = 120
        
        # Dial body
        self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill="#404040", outline="#b0b0b0", width=4)
        self.canvas.create_oval(cx-r+20, cy-r+20, cx+r-20, cy+r-20, fill="#2a2a2a", outline="#606060", width=2)
        
        # Center grip knob
        self.canvas.create_oval(cx-30, cy-30, cx+30, cy+30, fill="#1a1a1a", outline="#d4af37", width=2)
        
        # Draw red indicator triangle at the top (0 mark reference)
        self.canvas.create_polygon(cx, cy-r-5, cx-8, cy-r+8, cx+8, cy-r+8, fill="#ef4444")
        
        # Draw tick marks and numbers
        # 50 values total. 360 / 50 = 7.2 degrees per value unit.
        for val in range(50):
            # Angular offset relative to 0 at the top (which is -90 degrees in math standard coordinates)
            angle_deg = (val - self.dial_val) * 7.2 - 90
            angle_rad = math.radians(angle_deg)
            
            # Coordinates
            x_outer = cx + r * math.cos(angle_rad)
            y_outer = cy + r * math.sin(angle_rad)
            
            # Thick ticks for 5s, thin ticks for others
            if val % 5 == 0:
                x_inner = cx + (r - 18) * math.cos(angle_rad)
                y_inner = cy + (r - 18) * math.sin(angle_rad)
                self.canvas.create_line(x_outer, y_outer, x_inner, y_inner, fill="#ffffff", width=2)
                
                # Draw number labels for every 10
                if val % 10 == 0:
                    x_text = cx + (r - 30) * math.cos(angle_rad)
                    y_text = cy + (r - 30) * math.sin(angle_rad)
                    self.canvas.create_text(x_text, y_text, text=str(val), fill="#d4af37", font=("Consolas", 10, "bold"))
            else:
                x_inner = cx + (r - 8) * math.cos(angle_rad)
                y_inner = cy + (r - 8) * math.sin(angle_rad)
                self.canvas.create_line(x_outer, y_outer, x_inner, y_inner, fill="#888888", width=1)
                
        # Current Value Display at Center
        self.canvas.create_text(cx, cy, text=str(self.dial_val), fill="#ffffff", font=("Consolas", 16, "bold"))
        
    def engage_tumbler(self):
        target = self.target_combo[self.current_stage]
        if self.dial_val == target:
            # Correct code entered for this stage!
            self.locks[self.current_stage] = True
            self.lock_labels[self.current_stage].configure(text=f"Tumbler {self.current_stage+1}: 🟢", fg="#4ade80")
            play_sound("wire_connect")
            self.current_stage += 1
            
            if self.current_stage == 3:
                # Safe unlocked!
                self.canvas.create_rectangle(50, 140, 300, 210, fill="#1f2937", outline="#4ade80", width=3)
                self.canvas.create_text(175, 175, text="SAFE CLICKED OPEN!", fill="#4ade80", font=("Consolas", 14, "bold"))
                self.update()
                self.after(1200)
                self.solve()
        else:
            # Mistake! Reset sequence
            play_sound("fail")
            self.current_stage = 0
            for i in range(3):
                self.locks[i] = False
                self.lock_labels[i].configure(text=f"Tumbler {i+1}: 🔴", fg="#ef4444")
            messagebox.showerror("Lock Jammed", "The safe gears click loudly. The lock reset!", parent=self)

    def get_hint(self):
        return "Rotate the dial and click 'Engage Tumbler' on these values sequentially:\n" \
               "1. Rotate to 30 and click Engage.\n" \
               "2. Rotate to 15 and click Engage.\n" \
               "3. Rotate to 45 and click Engage."

class WirePatchingPuzzle(PuzzleDialog):
    def __init__(self, parent, on_success):
        super().__init__(parent, "Re-wiring the Power Grid", on_success)
        
        lbl = tk.Label(self, text="Power grid is offline. Match terminal wires from Left to Right.\nClick and drag to trace. Avoid cross circuits!",
                       fg="#00f0ff", bg="#1e1e1e", font=("Consolas", 10, "bold"), pady=10)
        lbl.pack()
        
        # Grid variables
        self.canvas = tk.Canvas(self, width=600, height=400, bg="#111827", highlightthickness=2, highlightbackground="#00f0ff")
        self.canvas.pack(padx=20, pady=10)
        
        # Color palettes
        self.colors = {
            "red": ("#ef4444", "#fee2e2"),
            "blue": ("#3b82f6", "#dbeafe"),
            "green": ("#22c55e", "#dcfce7"),
            "yellow": ("#eab308", "#fef9c3"),
            "purple": ("#a855f7", "#f3e8ff")
        }
        
        self.left_ports = [
            {"id": 0, "color": "red", "x": 80, "y": 60},
            {"id": 1, "color": "blue", "x": 80, "y": 140},
            {"id": 2, "color": "green", "x": 80, "y": 220},
            {"id": 3, "color": "yellow", "x": 80, "y": 300},
            {"id": 4, "color": "purple", "x": 80, "y": 380}
        ]
        
        # Shuffle right port positions to make puzzle interesting
        shuffled_colors = ["blue", "purple", "red", "yellow", "green"]
        self.right_ports = []
        for idx, col in enumerate(shuffled_colors):
            self.right_ports.append({"id": idx, "color": col, "x": 520, "y": 60 + idx * 80})
            
        self.connections = {}  # maps left_port_id -> right_port_id
        
        # Dragging state
        self.active_drag = None  # left_port_id
        self.drag_current_xy = (0, 0)
        
        self.draw_board()
        
        # Bindings
        self.canvas.bind("<Button-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        
    def draw_board(self):
        self.canvas.delete("all")
        
        # Draw decorative grid background lines
        for x in range(0, 600, 40):
            self.canvas.create_line(x, 0, x, 400, fill="#1f2937", width=1)
        for y in range(0, 400, 40):
            self.canvas.create_line(0, y, 600, y, fill="#1f2937", width=1)
            
        # Draw permanent established connections
        for l_id, r_id in self.connections.items():
            l_port = self.left_ports[l_id]
            r_port = self.right_ports[r_id]
            col_hex = self.colors[l_port["color"]][0]
            # Draw glowing line backing
            self.canvas.create_line(l_port["x"], l_port["y"], r_port["x"], r_port["y"], fill=col_hex, width=6, capstyle=tk.ROUND)
            self.canvas.create_line(l_port["x"], l_port["y"], r_port["x"], r_port["y"], fill="#ffffff", width=2, capstyle=tk.ROUND)
            
        # Draw active drag line
        if self.active_drag is not None:
            l_port = self.left_ports[self.active_drag]
            col_hex = self.colors[l_port["color"]][0]
            cx, cy = self.drag_current_xy
            self.canvas.create_line(l_port["x"], l_port["y"], cx, cy, fill=col_hex, width=4, dash=(4, 4))
            
        # Draw Left Ports
        for port in self.left_ports:
            col_hex = self.colors[port["color"]][0]
            glow_hex = self.colors[port["color"]][1]
            # Outer port glow rim
            self.canvas.create_oval(port["x"]-16, port["y"]-16, port["x"]+16, port["y"]+16, fill="#111", outline=col_hex, width=2)
            # Inner peg
            self.canvas.create_oval(port["x"]-8, port["y"]-8, port["x"]+8, port["y"]+8, fill=col_hex, outline="#fff")
            
        # Draw Right Ports
        for port in self.right_ports:
            col_hex = self.colors[port["color"]][0]
            # Outer port glow rim
            self.canvas.create_oval(port["x"]-16, port["y"]-16, port["x"]+16, port["y"]+16, fill="#111", outline=col_hex, width=2)
            # Inner peg
            self.canvas.create_oval(port["x"]-8, port["y"]-8, port["x"]+8, port["y"]+8, fill=col_hex, outline="#fff")
            
    def on_press(self, event):
        x, y = event.x, event.y
        # Check if click is on any left port that is NOT yet connected
        for port in self.left_ports:
            dist = math.hypot(x - port["x"], y - port["y"])
            if dist < 18 and port["id"] not in self.connections:
                self.active_drag = port["id"]
                self.drag_current_xy = (x, y)
                play_sound("click")
                break
                
    def on_drag(self, event):
        if self.active_drag is not None:
            self.drag_current_xy = (event.x, event.y)
            self.draw_board()
            
    def on_release(self, event):
        if self.active_drag is None:
            return
            
        x, y = event.x, event.y
        matched = False
        
        # Check if release is over any right port
        for r_port in self.right_ports:
            dist = math.hypot(x - r_port["x"], y - r_port["y"])
            if dist < 20:
                # Check color matching
                l_port = self.left_ports[self.active_drag]
                if l_port["color"] == r_port["color"]:
                    # Create lock connection
                    self.connections[self.active_drag] = r_port["id"]
                    play_sound("wire_connect")
                    matched = True
                break
                
        if not matched:
            play_sound("fail")
            
        self.active_drag = None
        self.draw_board()
        
        # Check victory
        if len(self.connections) == 5:
            # Success
            self.canvas.create_text(300, 200, text="CIRCUIT ENERGIZED - GRID ONLINE!", fill="#4ade80", font=("Consolas", 14, "bold"))
            self.update()
            self.after(1200)
            self.solve()

    def get_hint(self):
        return "Drag wires from the left ports to the right ports of the matching color:\n" \
               "- Red to Red\n- Blue to Blue\n- Green to Green\n- Yellow to Yellow\n- Purple to Purple"

class SimonSaysPuzzle(PuzzleDialog):
    def __init__(self, parent, on_success):
        super().__init__(parent, "Bypassing Mainframe Security", on_success)
        
        lbl = tk.Label(self, text="Watch the pattern flashing on the terminals.\nReplicate it exactly to download security access.",
                       fg="#e2e8f0", bg="#1e1e1e", font=("Consolas", 10, "bold"), pady=10)
        lbl.pack()
        
        self.canvas = tk.Canvas(self, width=400, height=400, bg="#111827", highlightthickness=2, highlightbackground="#d4af37")
        self.canvas.pack(padx=20, pady=10)
        
        # Button positions
        self.pad_coords = [
            {"id": 0, "color": "#1e3a8a", "lit": "#60a5fa", "name": "BLUE", "x1": 50, "y1": 50, "x2": 180, "y2": 180},
            {"id": 1, "color": "#78350f", "lit": "#facc15", "name": "GOLD", "x1": 220, "y1": 50, "x2": 350, "y2": 180},
            {"id": 2, "color": "#7f1d1d", "lit": "#f87171", "name": "RED", "x1": 50, "y1": 220, "x2": 180, "y2": 350},
            {"id": 3, "color": "#064e3b", "lit": "#4ade80", "name": "GREEN", "x1": 220, "y1": 220, "x2": 350, "y2": 350}
        ]
        
        # Play state
        self.sequence = []
        self.player_input = []
        self.is_flashing = False
        self.target_sequence_len = 4
        
        self.btn_start = tk.Button(self, text="INITIATE SYNERGY MATRIX", font=("Consolas", 11, "bold"),
                                   bg="#00f0ff", fg="#000", activebackground="#4df3ff", activeforeground="#000",
                                   command=self.start_game, pady=6)
        self.btn_start.pack(pady=10)
        
        self.draw_pads()
        
        self.canvas.bind("<Button-1>", self.on_pad_click)
        
    def draw_pads(self, active_pad=None):
        self.canvas.delete("all")
        for pad in self.pad_coords:
            color = pad["lit"] if active_pad == pad["id"] else pad["color"]
            outline_color = "#00f0ff" if active_pad == pad["id"] else "#4b5563"
            self.canvas.create_rectangle(pad["x1"], pad["y1"], pad["x2"], pad["y2"], fill=color, outline=outline_color, width=3)
            
    def start_game(self):
        self.btn_start.configure(state=tk.DISABLED)
        self.sequence = [random.randint(0, 3) for _ in range(self.target_sequence_len)]
        self.player_input = []
        self.play_sequence()
        
    def play_sequence(self):
        self.is_flashing = True
        self.parent.update_idletasks()
        
        delay = 600
        for i, pad_id in enumerate(self.sequence):
            self.after(i * delay, lambda p=pad_id: self.flash_pad(p))
            
        self.after(len(self.sequence) * delay, self.enable_player)
        
    def flash_pad(self, pad_id):
        self.draw_pads(pad_id)
        # Beep frequency depending on color
        freqs = [600, 800, 1000, 1200]
        try:
            winsound.Beep(freqs[pad_id], 150)
        except Exception:
            pass
        self.after(200, lambda: self.draw_pads(None))
        
    def enable_player(self):
        self.is_flashing = False
        
    def on_pad_click(self, event):
        if self.is_flashing or len(self.sequence) == 0:
            return
            
        x, y = event.x, event.y
        clicked_pad = None
        for pad in self.pad_coords:
            if pad["x1"] <= x <= pad["x2"] and pad["y1"] <= y <= pad["y2"]:
                clicked_pad = pad["id"]
                break
                
        if clicked_pad is not None:
            # Visual click reaction
            self.flash_pad(clicked_pad)
            self.player_input.append(clicked_pad)
            
            # Check correctness
            step = len(self.player_input) - 1
            if self.player_input[step] != self.sequence[step]:
                play_sound("fail")
                messagebox.showerror("Access Denied", "Encryption signature mismatch! Security matrix reset.", parent=self)
                self.btn_start.configure(state=tk.NORMAL)
                self.sequence = []
                self.player_input = []
            elif len(self.player_input) == len(self.sequence):
                # Correctly input whole pattern!
                self.canvas.create_rectangle(30, 160, 370, 240, fill="#111827", outline="#4ade80", width=3)
                self.canvas.create_text(200, 200, text="SIGNATURE AUTHENTICATED!", fill="#4ade80", font=("Consolas", 13, "bold"))
                self.update()
                self.after(1200)
                self.solve()

    def get_hint(self):
        if not self.sequence:
            return "Click 'INITIATE SYNERGY MATRIX' to start the test first."
        names = [self.pad_coords[i]["name"] for i in self.sequence]
        return f"Replicate this exact sequence of color flashes:\n{' ➔ '.join(names)}"

class LaserRoutingPuzzle(PuzzleDialog):
    def __init__(self, parent, on_success):
        super().__init__(parent, "Laser Vector Refraction", on_success)
        
        lbl = tk.Label(self, text="Direct the thermal laser beam into the green receptor sensor.\nClick empty tiles to cycle/rotate mirrors: Empty ➔ Mirror [/] ➔ Mirror [\\] ➔ Empty.",
                       fg="#e2e8f0", bg="#1e1e1e", font=("Consolas", 9, "bold"), pady=10)
        lbl.pack()
        
        # Grid parameters: 5x5 grid
        self.grid_size = 5
        self.cell_sz = 60
        self.canvas_sz = self.grid_size * self.cell_sz
        
        self.canvas = tk.Canvas(self, width=self.canvas_sz, height=self.canvas_sz, bg="#000000", highlightthickness=2, highlightbackground="#ff3b30")
        self.canvas.pack(padx=20, pady=10)
        
        # Grid data: empty string "", "/" (slash mirror), "\\" (backslash mirror), or "W" (solid blocking wall)
        self.grid = [
            ["", "", "", "W", ""],
            ["", "W", "", "", ""],
            ["", "", "", "W", ""],
            ["", "", "W", "", ""],
            ["", "", "", "", ""]
        ]
        
        self.source = (0, 0) # Start top-left
        self.target = (4, 4) # Finish bottom-right
        
        self.draw_grid()
        self.canvas.bind("<Button-1>", self.on_tile_click)
        
    def draw_grid(self):
        self.canvas.delete("all")
        
        # Draw cells
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                x1 = c * self.cell_sz
                y1 = r * self.cell_sz
                x2 = x1 + self.cell_sz
                y2 = y1 + self.cell_sz
                
                # Check state
                state = self.grid[r][c]
                if (r, c) == self.source:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#1e1e24", outline="#ff3b30", width=2)
                    self.canvas.create_oval(x1+15, y1+15, x2-15, y2-15, fill="#ff3b30", outline="#fff")
                    self.canvas.create_text(x1+30, y1+30, text="LASER", fill="#ffffff", font=("Consolas", 8, "bold"))
                elif (r, c) == self.target:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#1e241e", outline="#30ff30", width=2)
                    self.canvas.create_oval(x1+15, y1+15, x2-15, y2-15, fill="#30ff30", outline="#fff")
                    self.canvas.create_text(x1+30, y1+30, text="SENSOR", fill="#000", font=("Consolas", 8, "bold"))
                elif state == "W":
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#374151", outline="#111827", width=2)
                    # Cross hatch pattern on wall blocks
                    self.canvas.create_line(x1, y1, x2, y2, fill="#111827")
                    self.canvas.create_line(x1, y2, x2, y1, fill="#111827")
                else:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="#090d16", outline="#1e293b", width=1)
                    
                # Draw mirrors
                if state == "/":
                    self.canvas.create_line(x1+10, y2-10, x2-10, y1+10, fill="#00f0ff", width=4)
                    self.canvas.create_oval(x1+5, y2-15, x1+15, y2-5, fill="#38bdf8")
                    self.canvas.create_oval(x2-15, y1+5, x2-5, y1+15, fill="#38bdf8")
                elif state == "\\":
                    self.canvas.create_line(x1+10, y1+10, x2-10, y2-10, fill="#00f0ff", width=4)
                    self.canvas.create_oval(x1+5, y1+5, x1+15, y1+15, fill="#38bdf8")
                    self.canvas.create_oval(x2-15, y2-15, x2-5, y2-5, fill="#38bdf8")
                    
        # Trace laser beam
        self.trace_laser()
        
    def trace_laser(self):
        # Coordinates path to draw
        path_coords = []
        
        # Start at source, center of (0,0) cell
        r, c = self.source
        cx = c * self.cell_sz + self.cell_sz // 2
        cy = r * self.cell_sz + self.cell_sz // 2
        path_coords.append((cx, cy))
        
        # Initial direction: Right (row_delta=0, col_delta=1)
        dr, dc = 0, 1
        
        visited = set()
        hit_sensor = False
        
        # Loop limit of 30 steps to prevent lockups on circular paths
        for _ in range(30):
            # Visited tracker includes cell and arrival direction to detect loops
            state_key = (r, c, dr, dc)
            if state_key in visited:
                break
            visited.add(state_key)
            
            # Step in current direction
            nr, nc = r + dr, c + dc
            if not (0 <= nr < self.grid_size and 0 <= nc < self.grid_size):
                # Out of bounds - hit boundary, draw last point and stop
                bx = c * self.cell_sz + self.cell_sz // 2 + dc * (self.cell_sz // 2)
                by = r * self.cell_sz + self.cell_sz // 2 + dr * (self.cell_sz // 2)
                path_coords.append((bx, by))
                break
                
            r, c = nr, nc
            cx = c * self.cell_sz + self.cell_sz // 2
            cy = r * self.cell_sz + self.cell_sz // 2
            path_coords.append((cx, cy))
            
            # Check target sensor hit
            if (r, c) == self.target:
                hit_sensor = True
                break
                
            # Check wall block collision
            cell_state = self.grid[r][c]
            if cell_state == "W":
                # Stopped by block
                break
                
            # Mirror reflection logic
            if cell_state == "/":
                # dr, dc swaps signs and values
                # Right (0,1) -> Up (-1,0)
                # Left (0,-1) -> Down (1,0)
                # Up (-1,0) -> Right (0,1)
                # Down (1,0) -> Left (0,-1)
                dr, dc = -dc, -dr
            elif cell_state == "\\":
                # Right (0,1) -> Down (1,0)
                # Left (0,-1) -> Up (-1,0)
                # Up (-1,0) -> Left (0,-1)
                # Down (1,0) -> Right (0,1)
                dr, dc = dc, dr
                
        # Draw the laser lines
        for i in range(len(path_coords) - 1):
            x1, y1 = path_coords[i]
            x2, y2 = path_coords[i+1]
            self.canvas.create_line(x1, y1, x2, y2, fill="#ef4444", width=4, capstyle=tk.ROUND)
            self.canvas.create_line(x1, y1, x2, y2, fill="#fca5a5", width=1, capstyle=tk.ROUND)
            
        if hit_sensor:
            play_sound("laser")
            # Glow sensor
            tx1 = self.target[1] * self.cell_sz + 5
            ty1 = self.target[0] * self.cell_sz + 5
            tx2 = tx1 + self.cell_sz - 10
            ty2 = ty1 + self.cell_sz - 10
            self.canvas.create_oval(tx1, ty1, tx2, ty2, fill="#22c55e", outline="#ffffff", width=3)
            self.canvas.create_text(self.canvas_sz//2, self.canvas_sz//2, text="MATRIX UNLOCKED!\nVECTOR SYMBOL: CHRONOS", fill="#4ade80", font=("Consolas", 14, "bold"), justify=tk.CENTER)
            self.update()
            self.after(1500)
            self.solve()
            
    def on_tile_click(self, event):
        x, y = event.x, event.y
        c = x // self.cell_sz
        r = y // self.cell_sz
        
        # Verify coordinates are in bounds and not source or target or solid wall
        if (0 <= r < self.grid_size and 0 <= c < self.grid_size and 
            (r, c) != self.source and (r, c) != self.target and self.grid[r][c] != "W"):
            
            play_sound("click")
            # Cycle state: "" -> "/" -> "\\" -> ""
            curr = self.grid[r][c]
            if curr == "":
                self.grid[r][c] = "/"
            elif curr == "/":
                self.grid[r][c] = "\\"
            else:
                self.grid[r][c] = ""
                
            self.draw_grid()

    def get_hint(self):
        return "Place and cycle mirrors (by clicking empty grid cells) at these locations:\n" \
               "- Row 1, Col 3: Set to '\\'\n" \
               "- Row 3, Col 3: Set to '/'\n" \
               "- Row 3, Col 4: Set to '\\'\n" \
               "- Row 5, Col 4: Set to '/'\n\n" \
               "Note: Grid is 1-indexed from Top-Left. The final vector code is 'CHRONOS'."

class RingAlignmentPuzzle(PuzzleDialog):
    def __init__(self, parent, on_success):
        super().__init__(parent, "Quantum Node Vector Sync", on_success)
        
        lbl = tk.Label(self, text="Synchronize all node vectors by rotating the nested rings.\nClick the rings to rotate them by 45 degrees.\nAlign the gold slots horizontally to the RIGHT (0°).",
                       fg="#e2e8f0", bg="#1e1e1e", font=("Consolas", 9, "bold"), pady=10)
        lbl.pack()
        
        self.canvas = tk.Canvas(self, width=400, height=400, bg="#111827", highlightthickness=2, highlightbackground="#a855f7")
        self.canvas.pack(padx=20, pady=10)
        
        # Angles of rings: 3 concentric rings (Outer=0, Middle=1, Inner=2)
        # Angles in degrees (multiples of 45)
        self.ring_angles = [135, 270, 90]
        self.ring_radii = [130, 90, 50]
        
        self.draw_rings()
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
    def draw_rings(self):
        self.canvas.delete("all")
        cx, cy = 200, 200
        
        # Draw crosshair background guidelines
        self.canvas.create_line(40, cy, 360, cy, fill="#1f2937", dash=(2, 2))
        self.canvas.create_line(cx, 40, cx, 360, fill="#1f2937", dash=(2, 2))
        
        # Target alignment arrow at 0 degrees (pointing right)
        self.canvas.create_polygon(345, cy, 335, cy-8, 335, cy+8, fill="#eab308")
        
        # Draw concentric rings
        for idx in range(3):
            r = self.ring_radii[idx]
            angle = self.ring_angles[idx]
            
            # Draw ring circle line
            self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill="", outline="#4b5563", width=2)
            
            # Draw the rotating indicator node on the ring
            rad = math.radians(angle)
            nx = cx + r * math.cos(rad)
            ny = cy + r * math.sin(rad)
            
            self.canvas.create_oval(nx-10, ny-10, nx+10, ny+10, fill="#d4af37", outline="#ffffff", width=2)
            self.canvas.create_text(nx, ny, text=str(idx+1), fill="#000", font=("Consolas", 8, "bold"))
            
        # Draw core glowing power cell
        self.canvas.create_oval(cx-20, cy-20, cx+20, cy+20, fill="#a855f7", outline="#c084fc", width=2)
        
    def on_canvas_click(self, event):
        x, y = event.x, event.y
        cx, cy = 200, 200
        dist = math.hypot(x - cx, y - cy)
        
        # Find which ring zone was clicked
        clicked_ring = None
        if 35 <= dist <= 70:
            clicked_ring = 2  # Inner
        elif 75 <= dist <= 110:
            clicked_ring = 1  # Middle
        elif 115 <= dist <= 150:
            clicked_ring = 0  # Outer
            
        if clicked_ring is not None:
            play_sound("click")
            # Rotate by 45 degrees clockwise
            self.ring_angles[clicked_ring] = (self.ring_angles[clicked_ring] + 45) % 360
            self.draw_rings()
            self.check_victory()
            
    def check_victory(self):
        # Correctly aligned when all angles are 0 (pointing straight right)
        if all(a == 0 for a in self.ring_angles):
            self.canvas.create_rectangle(60, 160, 340, 240, fill="#111827", outline="#a855f7", width=3)
            self.canvas.create_text(200, 200, text="VECTOR ALIGNMENT SECURED!\nDECRYPTION: E S C A P E", fill="#a855f7", font=("Consolas", 12, "bold"), justify=tk.CENTER)
            self.update()
            self.after(1500)
            self.solve()

    def get_hint(self):
        return "Click on the Concentric Rings (Outer, Middle, Inner) to rotate them.\n" \
               "Align all three gold circular nodes to point straight to the RIGHT (0° axis).\n\n" \
               "Once aligned, the decryption portal key is 'ESCAPE'."
