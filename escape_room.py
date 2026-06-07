import tkinter as tk
from tkinter import messagebox, ttk
import time
import os
import winsound

# Import our custom room graphics and puzzles
import rooms
import puzzles

class GameState:
    def __init__(self):
        self.time_left = 900  # 15 minutes (900 seconds)
        self.inventory = []
        self.selected_item = None
        self.current_room_id = 1
        
        # Room 1 Flags
        self.books_solved = False
        self.desk_unlocked = False
        self.safe_solved = False
        
        # Room 2 Flags
        self.reactor_power = False
        self.server_solved = False
        self.containment_open = False
        self.gate_powered = False
        
        # Room 3 Flags
        self.laser_solved = False
        self.rings_solved = False
        
    def add_to_inventory(self, item):
        if item not in self.inventory:
            self.inventory.append(item)
            return True
        return False
        
    def remove_from_inventory(self, item):
        if item in self.inventory:
            self.inventory.remove(item)
            if self.selected_item == item:
                self.selected_item = None
            return True
        return False

class EscapeRoomApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Chronos Vault: Interactive Escape Room")
        self.geometry("1040x780")  # will set size below
        self.resizable(False, False)
        self.configure(bg="#121214")
        
        # Game State
        self.state = GameState()
        self.all_rooms = rooms.get_rooms()
        
        # Set up GUI layouts
        self.create_styles()
        self.build_ui()
        
        # Start game
        self.load_room(1)
        self.start_timer()
        
        # Bind keyboard escape shortcut
        self.bind("<Escape>", lambda e: self.confirm_quit())
        
    def create_styles(self):
        # Center the main window
        window_width = 1040
        window_height = 740
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        cx = int((screen_width / 2) - (window_width / 2))
        cy = int((screen_height / 2) - (window_height / 2))
        self.geometry(f"{window_width}x{window_height}+{cx}+{cy}")
        
    def build_ui(self):
        # 1. Header Frame (Room name, Timer)
        self.header_frame = tk.Frame(self, bg="#1e1e24", height=60, highlightthickness=1, highlightbackground="#2d2d30")
        self.header_frame.pack(fill=tk.X, side=tk.TOP)
        self.header_frame.pack_propagate(False)
        
        self.lbl_room_name = tk.Label(self.header_frame, text="CHRONOS VAULT", fg="#d4af37", bg="#1e1e24",
                                      font=("Courier New", 16, "bold"), padx=20)
        self.lbl_room_name.pack(side=tk.LEFT, fill=tk.Y)
        
        self.timer_frame = tk.Frame(self.header_frame, bg="#1e1e24")
        self.timer_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=20)
        
        self.lbl_timer_title = tk.Label(self.timer_frame, text="TIME REMAINING: ", fg="#888", bg="#1e1e24",
                                        font=("Consolas", 11, "bold"))
        self.lbl_timer_title.pack(side=tk.LEFT, fill=tk.Y)
        
        self.lbl_timer = tk.Label(self.timer_frame, text="15:00", fg="#ff3333", bg="#1e1e24",
                                  font=("Consolas", 18, "bold"))
        self.lbl_timer.pack(side=tk.LEFT, fill=tk.Y)
        
        # 2. Main Middle Area (Split screen: Canvas left, Inventory right)
        self.middle_frame = tk.Frame(self, bg="#121214")
        self.middle_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left Canvas Viewport
        self.view_container = tk.Frame(self.middle_frame, bg="#121214")
        self.view_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.view_container, width=700, height=450, bg="#1e1e1e",
                                highlightthickness=2, highlightbackground="#2d2d30")
        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<Motion>", self.on_canvas_hover)
        
        # Status Bar / Tooltip bar under Canvas
        self.lbl_status = tk.Label(self.view_container, text="Hover over objects to inspect them...",
                                   fg="#888899", bg="#121214", font=("Consolas", 10, "italic"), anchor="w", pady=5)
        self.lbl_status.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Right Inventory Bar
        self.inv_frame = tk.Frame(self.middle_frame, bg="#1c1c1e", width=300,
                                  highlightthickness=1, highlightbackground="#2d2d30")
        self.inv_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        self.inv_frame.pack_propagate(False)
        
        inv_title = tk.Label(self.inv_frame, text="INVENTORY", fg="#d4af37", bg="#1c1c1e",
                             font=("Courier New", 12, "bold"), pady=10)
        inv_title.pack(fill=tk.X)
        
        # Inventory slots container
        self.slots_container = tk.Frame(self.inv_frame, bg="#1c1c1e")
        self.slots_container.pack(fill=tk.BOTH, expand=True, padx=10)
        
        self.inv_buttons = []
        for i in range(6):
            btn = tk.Button(self.slots_container, text=f"[ Empty Slot {i+1} ]", font=("Consolas", 9),
                            fg="#555", bg="#18181b", activebackground="#202024", activeforeground="#888",
                            height=2, bd=1, relief=tk.FLAT, command=lambda idx=i: self.select_inventory_slot(idx))
            btn.pack(fill=tk.X, pady=4)
            self.inv_buttons.append(btn)
            
        # 3. Bottom Narrative Log Panel
        self.log_frame = tk.Frame(self, bg="#18181b", height=160, highlightthickness=1, highlightbackground="#2d2d30")
        self.log_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=10, pady=(0, 10))
        self.log_frame.pack_propagate(False)
        
        # Scrollbar and text log widget
        scroll = tk.Scrollbar(self.log_frame)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.txt_log = tk.Text(self.log_frame, bg="#121214", fg="#a7f3d0", font=("Consolas", 10),
                              yscrollcommand=scroll.set, wrap=tk.WORD, bd=0, padx=10, pady=10)
        self.txt_log.pack(fill=tk.BOTH, expand=True)
        scroll.config(command=self.txt_log.yview)
        
        # Text log colors
        self.txt_log.tag_config("system", foreground="#c084fc")
        self.txt_log.tag_config("item", foreground="#fbbf24")
        self.txt_log.tag_config("error", foreground="#f43f5e")
        self.txt_log.tag_config("room1", foreground="#a7f3d0")
        self.txt_log.tag_config("room2", foreground="#67e8f9")
        self.txt_log.tag_config("room3", foreground="#f472b6")
        
    def start_timer(self):
        if self.state.time_left > 0:
            self.state.time_left -= 1
            
            # Format display
            mins = self.state.time_left // 60
            secs = self.state.time_left % 60
            self.lbl_timer.configure(text=f"{mins:02d}:{secs:02d}")
            
            # Intensify visuals if time runs low
            if self.state.time_left <= 120:
                # Flash timer label background
                curr_bg = self.lbl_timer.cget("bg")
                next_bg = "#5f0a0a" if curr_bg == "#1e1e24" else "#1e1e24"
                self.lbl_timer.configure(bg=next_bg)
                
            # Call loop again in 1 second
            self.after(1000, self.start_timer)
        else:
            self.trigger_game_over()
            
    def load_room(self, room_id):
        self.state.current_room_id = room_id
        room = self.all_rooms[room_id]
        
        # Update header
        self.lbl_room_name.configure(text=f"ROOM {room_id}: {room.name.upper()}")
        
        # Redraw background and objects
        self.redraw_viewport()
        
        # Print entry text to log
        self.log_message("\n" + "="*60, "system")
        self.log_message(f"ENTERING {room.name}", "system")
        self.log_message("="*60, "system")
        self.typewriter_log(room.description, f"room{room_id}")
        
    def redraw_viewport(self):
        # Pass state dictionary to room drawing
        state_dict = {
            "books_solved": self.state.books_solved,
            "desk_unlocked": self.state.desk_unlocked,
            "safe_solved": self.state.safe_solved,
            "reactor_power": self.state.reactor_power,
            "server_solved": self.state.server_solved,
            "containment_open": self.state.containment_open,
            "gate_powered": self.state.gate_powered,
            "laser_solved": self.state.laser_solved,
            "rings_solved": self.state.rings_solved
        }
        rooms.draw_room_canvas(self.canvas, self.state.current_room_id, state_dict)
        
    def log_message(self, message, tag="info"):
        self.txt_log.configure(state=tk.NORMAL)
        self.txt_log.insert(tk.END, message + "\n", tag)
        self.txt_log.see(tk.END)
        self.txt_log.configure(state=tk.DISABLED)
        
    def typewriter_log(self, text, tag, index=0):
        # Implements nice typewriter flow for descriptions
        if index < len(text):
            self.txt_log.configure(state=tk.NORMAL)
            self.txt_log.insert(tk.END, text[index], tag)
            self.txt_log.see(tk.END)
            self.txt_log.configure(state=tk.DISABLED)
            # Speed up slightly for long logs
            delay = 15 if len(text) > 100 else 25
            self.after(delay, lambda: self.typewriter_log(text, tag, index + 1))
        else:
            self.txt_log.configure(state=tk.NORMAL)
            self.txt_log.insert(tk.END, "\n")
            self.txt_log.configure(state=tk.DISABLED)
            
    def update_inventory_ui(self):
        # Map item names to emojis
        emoji_map = {
            "Brass Key": "🔑 Brass Key",
            "Coded Scroll": "📜 Coded Scroll",
            "Iron Key": "🗝️ Iron Key",
            "Access Card": "💳 Access Card",
            "Energy Core": "🔴 Energy Core"
        }
        
        for idx in range(6):
            if idx < len(self.state.inventory):
                item = self.state.inventory[idx]
                disp_text = emoji_map.get(item, item)
                
                # Check if selected
                if self.state.selected_item == item:
                    self.inv_buttons[idx].configure(text=f"> {disp_text.upper()} <", fg="#121214", bg="#fbbf24")
                else:
                    self.inv_buttons[idx].configure(text=disp_text, fg="#fbbf24", bg="#27272a")
            else:
                self.inv_buttons[idx].configure(text="[ Empty Slot ]", fg="#444", bg="#18181b")
                
    def select_inventory_slot(self, index):
        if index < len(self.state.inventory):
            item = self.state.inventory[index]
            puzzles.play_sound("click")
            if self.state.selected_item == item:
                self.state.selected_item = None
                self.log_message(f"Deselected: {item}", "system")
            else:
                self.state.selected_item = item
                self.log_message(f"Selected item: {item}. Use this item by clicking on an object in the room.", "system")
                # Show inspect description if any
                self.inspect_inventory_item(item)
            self.update_inventory_ui()
            
    def inspect_inventory_item(self, item):
        descriptions = {
            "Brass Key": "An ornate brass key with clockwork patterns on the handle. Looks like it fits a small drawer.",
            "Coded Scroll": "A small scroll reading: 'Turn Clockwise to 30, Counter to 15, Clockwise to 45. Enter when ready.'",
            "Iron Key": "A heavy, cold iron key. This must open the exit oak door.",
            "Access Card": "A mainframe administration keycard with holographic security stripes.",
            "Energy Core": "A vibrating, hot cell containing dense plasma. It hums with portal energy."
        }
        if item in descriptions:
            self.log_message(f"INSPECT: {descriptions[item]}", "item")
            
    def on_canvas_hover(self, event):
        x, y = event.x, event.y
        room = self.all_rooms[self.state.current_room_id]
        
        # Check if mouse is over any hotspot
        hovered_hotspot = None
        for hs in room.hotspots:
            if hs["x1"] <= x <= hs["x2"] and hs["y1"] <= y <= hs["y2"]:
                hovered_hotspot = hs
                break
                
        if hovered_hotspot:
            self.lbl_status.configure(text=f"Inspect {hovered_hotspot['name']}: {hovered_hotspot['tooltip']}", fg="#fbbf24")
            self.canvas.configure(cursor="hand2")
        else:
            self.lbl_status.configure(text="Hover over objects to inspect them...", fg="#888899")
            self.canvas.configure(cursor="")
            
    def on_canvas_click(self, event):
        x, y = event.x, event.y
        room = self.all_rooms[self.state.current_room_id]
        
        # Find clicked hotspot
        clicked_hs = None
        for hs in room.hotspots:
            if hs["x1"] <= x <= hs["x2"] and hs["y1"] <= y <= hs["y2"]:
                clicked_hs = hs
                break
                
        if clicked_hs:
            name = clicked_hs["name"]
            puzzles.play_sound("click")
            self.handle_object_interaction(name)
            
    def handle_object_interaction(self, obj_name):
        # --- ROOM 1 INTERACTIONS ---
        if self.state.current_room_id == 1:
            if obj_name == "Bookshelf":
                if self.state.books_solved:
                    self.log_message("The bookshelf compartment is empty. You already retrieved the Brass Key.", "room1")
                else:
                    self.log_message("You examine the bookshelf. The books are in disarray...", "room1")
                    puzzles.BookShelfPuzzle(self, self.on_books_solved)
                    
            elif obj_name == "Writing Desk":
                if self.state.desk_unlocked:
                    self.log_message("The writing desk drawer is open. The scroll has already been retrieved.", "room1")
                else:
                    if self.state.selected_item == "Brass Key":
                        self.state.desk_unlocked = True
                        self.state.remove_from_inventory("Brass Key")
                        self.state.add_to_inventory("Coded Scroll")
                        puzzles.play_sound("wire_connect")
                        self.log_message("You unlock the desk drawer with the Brass Key. Inside, you find a rolled Coded Scroll!", "item")
                        self.redraw_viewport()
                        self.update_inventory_ui()
                    else:
                        self.log_message("The mahogany drawer is locked tight. It needs some sort of brass key.", "room1")
                        
            elif obj_name == "Old Safe":
                if self.state.safe_solved:
                    self.log_message("The safe door is open, it is empty.", "room1")
                else:
                    self.log_message("You look closely at the heavy dial lock safe...", "room1")
                    puzzles.SafeDialPuzzle(self, self.on_safe_solved)
                    
            elif obj_name == "Oak Door":
                if self.state.selected_item == "Iron Key":
                    self.state.remove_from_inventory("Iron Key")
                    puzzles.play_sound("success")
                    self.log_message("The heavy lock clicks! You swing the oak door open and step through...", "system")
                    self.update_inventory_ui()
                    self.after(1000, lambda: self.load_room(2))
                else:
                    self.log_message("A sturdy oak door. It is locked. It requires a heavy iron key.", "room1")
                    
            elif obj_name == "Candlestick":
                self.log_message("It is cold to the touch. The wax has melted into the holder.", "room1")
                
            elif obj_name == "Grandfather Clock":
                self.log_message("The old clock seems broken. It stands completely still at exactly 12:00.", "room1")
                
        # --- ROOM 2 INTERACTIONS ---
        elif self.state.current_room_id == 2:
            if obj_name == "Power Matrix":
                if self.state.reactor_power:
                    self.log_message("The power matrix terminals are stable and glowing neon cyan. Grid is online.", "room2")
                else:
                    puzzles.WirePatchingPuzzle(self, self.on_wires_solved)
                    
            elif obj_name == "Server Console":
                if not self.state.reactor_power:
                    self.log_message("The server screens are black. There is no power. Find a way to restore grid power.", "error")
                elif self.state.server_solved:
                    self.log_message("The server console is fully synchronized. The card slot is empty.", "room2")
                else:
                    self.log_message("Accessing server database. Replicating interface handshake sequence...", "room2")
                    puzzles.SimonSaysPuzzle(self, self.on_server_solved)
                    
            elif obj_name == "Glass Containment":
                if self.state.containment_open:
                    self.log_message("The cylinder glass is retracted. The Energy Core has been removed.", "room2")
                else:
                    if self.state.selected_item == "Access Card":
                        self.state.containment_open = True
                        self.state.remove_from_inventory("Access Card")
                        self.state.add_to_inventory("Energy Core")
                        puzzles.play_sound("success")
                        self.log_message("You swipe the Access Card. The glass cylinder retracts and you retrieve the glowing plasma Energy Core!", "item")
                        self.redraw_viewport()
                        self.update_inventory_ui()
                    else:
                        self.log_message("The Energy Core is locked behind reinforced glass. An administration Access Card swipe is required.", "room2")
                        
            elif obj_name == "Blast Gate":
                if self.state.selected_item == "Energy Core":
                    self.state.remove_from_inventory("Energy Core")
                    self.state.gate_powered = True
                    puzzles.play_sound("success")
                    self.log_message("You load the Energy Core into the blast gate socket. The door releases with a heavy hydraulic hiss!", "system")
                    self.redraw_viewport()
                    self.update_inventory_ui()
                    self.after(1000, lambda: self.load_room(3))
                else:
                    self.log_message("The massive hydraulic blast gate is unpowered. An extreme energy source is needed.", "room2")
                    
            elif obj_name == "Hologram Projector":
                self.log_message("The holographic beams project data lines about spacetime vectors.", "room2")
                
        # --- ROOM 3 INTERACTIONS ---
        elif self.state.current_room_id == 3:
            if obj_name == "Laser Matrix":
                if self.state.laser_solved:
                    self.log_message("The laser beam is perfectly locked onto the receiver. Decoded Vector: 'CHRONOS'", "item")
                else:
                    puzzles.LaserRoutingPuzzle(self, self.on_laser_solved)
                    
            elif obj_name == "Concentric Dial":
                if self.state.rings_solved:
                    self.log_message("The synchronizer rings are locked in position. Decrypted Key: 'ESCAPE'", "item")
                else:
                    puzzles.RingAlignmentPuzzle(self, self.on_rings_solved)
                    
            elif obj_name == "Floating Crystal":
                self.log_message("The crystal hums quietly, refracting cosmic rays into the portal core.", "room3")
                
            elif obj_name == "Time Portal":
                if not (self.state.laser_solved and self.state.rings_solved):
                    self.log_message("The rift portal is unstable! Correct the Laser Matrix and Align the Concentric Dial first.", "error")
                else:
                    self.open_final_keypad()
                    
    # --- PUZZLE SOLVED CALLBACKS ---
    def on_books_solved(self):
        self.state.books_solved = True
        self.state.add_to_inventory("Brass Key")
        self.log_message("A clicking sound echoes from the bookshelf! A hidden compartment opens: You found a Brass Key!", "item")
        self.redraw_viewport()
        self.update_inventory_ui()
        
    def on_safe_solved(self):
        self.state.safe_solved = True
        self.state.add_to_inventory("Iron Key")
        self.log_message("Clang! The heavy safe bolt releases. Inside, you find a heavy Iron Key!", "item")
        self.redraw_viewport()
        self.update_inventory_ui()
        
    def on_wires_solved(self):
        self.state.reactor_power = True
        self.log_message("BZZT! Power surges through the grid terminal. The server consoles flicker to life!", "system")
        self.redraw_viewport()
        
    def on_server_solved(self):
        self.state.server_solved = True
        self.state.add_to_inventory("Access Card")
        self.log_message("Success! The console slot lights up green and ejects a plastic Security Access Card!", "item")
        self.redraw_viewport()
        self.update_inventory_ui()
        
    def on_laser_solved(self):
        self.state.laser_solved = True
        self.log_message("The receptor flashes green! The holographic screen decrypts a symbol keyword: 'CHRONOS'", "system")
        self.redraw_viewport()
        
    def on_rings_solved(self):
        self.state.rings_solved = True
        self.log_message("The concentric rings align perfectly! The terminal displays the Decryption portal key: 'ESCAPE'", "system")
        self.redraw_viewport()
        
    # --- FINAL PORTAL INTERFACE ---
    def open_final_keypad(self):
        # Popup dialog to type portal keys
        dialog = tk.Toplevel(self)
        dialog.title("Portal Keypad Input")
        dialog.geometry("360x280")
        dialog.resizable(False, False)
        dialog.configure(bg="#111827")
        dialog.transient(self)
        dialog.grab_set()
        
        # Center dialog
        dialog.geometry("+{}+{}".format(self.winfo_rootx() + 150, self.winfo_rooty() + 150))
        
        title_lbl = tk.Label(dialog, text="TIME MACHINE WORMHOLE VECTOR", fg="#f43f5e", bg="#111827", font=("Consolas", 11, "bold"), pady=10)
        title_lbl.pack()
        
        # Field 1
        f1_lbl = tk.Label(dialog, text="1. Enter Vector Symbol (from Laser Grid):", fg="#9ca3af", bg="#111827", font=("Consolas", 10))
        f1_lbl.pack(anchor="w", padx=20, pady=(5, 0))
        entry_v = tk.Entry(dialog, bg="#1f2937", fg="#fff", insertbackground="#fff", font=("Consolas", 12), bd=1, justify="center")
        entry_v.pack(fill=tk.X, padx=20, pady=5)
        
        # Field 2
        f2_lbl = tk.Label(dialog, text="2. Enter Decryption Key (from Synchronizer):", fg="#9ca3af", bg="#111827", font=("Consolas", 10))
        f2_lbl.pack(anchor="w", padx=20, pady=(5, 0))
        entry_k = tk.Entry(dialog, bg="#1f2937", fg="#fff", insertbackground="#fff", font=("Consolas", 12), bd=1, justify="center")
        entry_k.pack(fill=tk.X, padx=20, pady=5)
        
        def check_portal():
            val1 = entry_v.get().strip().upper()
            val2 = entry_k.get().strip().upper()
            
            if val1 == "CHRONOS" and val2 == "ESCAPE":
                dialog.grab_release()
                dialog.destroy()
                self.trigger_victory()
            else:
                puzzles.play_sound("fail")
                messagebox.showerror("Error", "ACCESS REJECTED: Decryption keys mismatch! The coordinates are unstable.", parent=dialog)
                
        submit_btn = tk.Button(dialog, text="[ STABILIZE TEMPORAL MATRIX ]", bg="#22c55e", fg="#fff",
                               activebackground="#4ade80", activeforeground="#fff", font=("Consolas", 10, "bold"),
                               command=check_portal, pady=6)
        submit_btn.pack(fill=tk.X, padx=20, pady=20)
        
    def trigger_victory(self):
        puzzles.play_sound("success")
        self.state.time_left = 999999  # stop countdown from closing
        
        # Visual transition
        self.canvas.delete("all")
        self.canvas.configure(bg="#fff")
        self.update()
        time.sleep(0.1)
        self.canvas.configure(bg="#000")
        
        # Show final coordinates loading text
        self.canvas.create_text(350, 150, text="TEMPORAL CONDUIT RE-ESTABLISHED...", fill="#a855f7", font=("Courier New", 14, "bold"))
        self.canvas.create_text(350, 200, text="GRID COORDINATES: PRESENT DAY (2026)", fill="#00f0ff", font=("Courier New", 14, "bold"))
        self.canvas.create_text(350, 280, text="YOU ESCAPED!", fill="#22c55e", font=("Courier New", 24, "bold"))
        
        self.log_message("\n" + "*"*60, "system")
        self.log_message("VICTORY! The Chronos Portal sparks into brilliant white light.", "system")
        self.log_message("You step through the wormhole as the space-time vault collapses behind you.", "system")
        self.log_message("You successfully returned to the present day! Congratulations!", "system")
        self.log_message("*"*60, "system")
        
        messagebox.showinfo("VICTORY", "Congratulations! You solved all the puzzles and escaped the Chronos Vault!")
        
    def trigger_game_over(self):
        puzzles.play_sound("fail")
        self.canvas.delete("all")
        self.canvas.configure(bg="#1c0a0a")
        self.canvas.create_text(350, 220, text="TIME PARADOX OCCURRED", fill="#ef4444", font=("Courier New", 20, "bold"))
        self.canvas.create_text(350, 260, text="You were lost forever in the space-time rift...", fill="#888", font=("Consolas", 12))
        
        self.log_message("\nGAME OVER: The timer ran out. You failed to escape.", "error")
        messagebox.showerror("GAME OVER", "Time ran out! You were trapped inside the Chronos Vault.")
        self.confirm_quit()
        
    def confirm_quit(self):
        if messagebox.askyesno("Quit Game", "Are you sure you want to exit Chronos Vault?"):
            self.destroy()

if __name__ == "__main__":
    app = EscapeRoomApp()
    app.mainloop()
