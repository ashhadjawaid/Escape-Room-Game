import tkinter as tk
import math

class Room:
    def __init__(self, room_id, name, bg_color, description):
        self.room_id = room_id
        self.name = name
        self.bg_color = bg_color
        self.description = description
        self.hotspots = []  # List of dicts representing clickable objects

    def add_hotspot(self, name, x1, y1, x2, y2, tooltip, action_type="inspect"):
        self.hotspots.append({
            "name": name,
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
            "tooltip": tooltip,
            "action_type": action_type
        })

def get_rooms():
    # Setup Room 1: Victorian Study
    r1 = Room(
        room_id=1,
        name="The Victorian Study (1888)",
        bg_color="#2c1a0e",  # Deep warm mahogany
        description=(
            "You find yourself in a Victorian-era study lined with old bookshelves, "
            "a heavy writing desk, and a iron safe. A grand oak door is locked tight. "
            "To escape, search the objects around you for clues and items."
        )
    )
    # Hotspots on 700x500 Canvas
    r1.add_hotspot("Bookshelf", 50, 80, 220, 320, "An old wooden bookshelf loaded with leather-bound books.")
    r1.add_hotspot("Writing Desk", 280, 240, 480, 400, "A dusty mahogany writing desk with a locked drawer.")
    r1.add_hotspot("Old Safe", 530, 280, 650, 400, "A heavy iron safe with a circular combinations lock.")
    r1.add_hotspot("Oak Door", 500, 80, 620, 280, "A massive wooden door with a large brass iron-key keyhole.")
    r1.add_hotspot("Candlestick", 310, 190, 340, 240, "A copper candlestick holder. The candle has long burned out.")
    r1.add_hotspot("Grandfather Clock", 20, 160, 80, 360, "The clock pendulum is still. It reads 12:00.")

    # Setup Room 2: Cyber Reactor (2088)
    r2 = Room(
        room_id=2,
        name="The Cyber Reactor (2088)",
        bg_color="#090d16",  # Neon carbon theme
        description=(
            "The air vibrates with mechanical hums. You are in a futuristic control center. "
            "Computer consoles blink, a central glass container glows with static blue light, "
            "and a thick steel blast gate blocks the exit. The power grid seems down."
        )
    )
    r2.add_hotspot("Power Matrix", 60, 120, 180, 260, "An electronic power terminal. Cables seem severed.")
    r2.add_hotspot("Server Console", 250, 160, 420, 300, "A multi-screen mainframe terminal console.")
    r2.add_hotspot("Glass Containment", 480, 140, 600, 340, "A high-security glass cylinder containing an active core.")
    r2.add_hotspot("Blast Gate", 620, 80, 680, 380, "A reinforced automated airlock blast door.")
    r2.add_hotspot("Hologram Projector", 290, 380, 380, 430, "A terminal projecting status lines in midair.")

    # Setup Room 3: Paradox Chamber
    r3 = Room(
        room_id=3,
        name="The Paradox Chamber (2588)",
        bg_color="#120c1f",  # Deep stellar purple
        description=(
            "Floating blocks, crystals, and mirrors hover in this shifting temporal room. "
            "A cosmic vortex swirls in the center—the Time Portal. "
            "To stabilize the wormhole, you need to input the correct spatial code keys."
        )
    )
    r3.add_hotspot("Laser Matrix", 80, 200, 200, 340, "A grid terminal projecting a thin laser emitter.")
    r3.add_hotspot("Concentric Dial", 500, 200, 620, 340, "A levitating metal dial made of nesting rings.")
    r3.add_hotspot("Floating Crystal", 280, 40, 420, 180, "A large violet crystal hovering in mid-air, focusing light.")
    r3.add_hotspot("Time Portal", 260, 180, 440, 420, "A swirling purple cosmic rift. The escape portal.")

    return {1: r1, 2: r2, 3: r3}

# Drawing helpers to render detailed stylized visual scenes on the 700x500 canvas
def draw_room_canvas(canvas, room_id, game_state):
    canvas.delete("all")
    
    if room_id == 1:
        draw_victorian_study(canvas, game_state)
    elif room_id == 2:
        draw_cyber_reactor(canvas, game_state)
    elif room_id == 3:
        draw_paradox_chamber(canvas, game_state)

def draw_victorian_study(canvas, game_state):
    # Background wall (antique green)
    canvas.create_rectangle(0, 0, 700, 360, fill="#2b3e2a", outline="")
    # Floor (dark wooden planks)
    canvas.create_rectangle(0, 360, 700, 500, fill="#3d2516", outline="")
    for i in range(0, 700, 70):
        canvas.create_line(i, 360, i - 50, 500, fill="#20110a", width=2)
    canvas.create_line(0, 360, 700, 360, fill="#20110a", width=3) # baseboard
    
    # 1. Bookshelf (x1=50, y1=80, x2=220, y2=320)
    canvas.create_rectangle(45, 75, 225, 325, fill="#4a2c16", outline="#251206", width=4)
    # Shelves
    canvas.create_line(45, 160, 225, 160, fill="#251206", width=4)
    canvas.create_line(45, 240, 225, 240, fill="#251206", width=4)
    
    # Draw books randomly on shelf
    # Top shelf books
    for x in range(55, 210, 15):
        h = 50 + (x % 3) * 8
        col = ["#8b263e", "#2c4a6f", "#6f5b2c", "#2c6f4a"][x % 4]
        canvas.create_rectangle(x, 156-h, x+12, 156, fill=col, outline="#111")
    # Mid shelf books
    for x in range(55, 210, 18):
        h = 45 + (x % 2) * 12
        col = ["#2c4a6f", "#8b263e", "#2c6f4a", "#6f5b2c"][x % 4]
        canvas.create_rectangle(x, 236-h, x+15, 236, fill=col, outline="#111")
    # Bottom shelf - some books, some empty space
    for x in range(55, 150, 16):
        h = 55
        col = ["#6f5b2c", "#2c6f4a", "#8b263e"][x % 3]
        canvas.create_rectangle(x, 316-h, x+13, 316, fill=col, outline="#111")
        
    # Bookshelf solved indicator
    if game_state.get("books_solved", False):
        canvas.create_rectangle(170, 275, 205, 310, fill="#1e1e1e", outline="#d4af37")
        canvas.create_text(187, 292, text="OPEN", fill="#4ade80", font=("Consolas", 8, "bold"))
        
    # 2. Writing Desk (x1=280, y1=240, x2=480, y2=400)
    # Legs
    canvas.create_rectangle(290, 320, 310, 440, fill="#5c3a21", outline="#251206")
    canvas.create_rectangle(450, 320, 470, 440, fill="#5c3a21", outline="#251206")
    # Desk body
    canvas.create_rectangle(275, 250, 485, 320, fill="#5c3a21", outline="#251206", width=2)
    # Draw drawer
    canvas.create_rectangle(310, 270, 450, 305, fill="#4a2c16", outline="#251206", width=2)
    # Keyhole or Drawer Handle
    canvas.create_oval(375, 283, 385, 293, fill="#d4af37", outline="#251206")
    if game_state.get("desk_unlocked", False):
        # Draw half-open drawer
        canvas.create_rectangle(310, 285, 450, 335, fill="#2b1a0e", outline="#251206")
        canvas.create_text(380, 310, text="📜 Scroll Inside", fill="#fbbf24", font=("Consolas", 9, "bold"))
        
    # Candlestick on desk
    canvas.create_rectangle(320, 230, 330, 250, fill="#b5a642", outline="#251206") # holder
    canvas.create_rectangle(322, 205, 328, 230, fill="#ffeedd", outline="") # candle
    
    # 3. Old Safe (x1=530, y1=280, x2=650, y2=400)
    # Stand
    canvas.create_rectangle(540, 390, 640, 430, fill="#1e293b", outline="#0f172a", width=2)
    # Safe box
    canvas.create_rectangle(525, 275, 655, 395, fill="#374151", outline="#1f2937", width=5)
    # Inside details / Dial lock
    canvas.create_oval(565, 310, 615, 360, fill="#111827", outline="#9ca3af", width=3)
    canvas.create_oval(583, 328, 597, 342, fill="#d4af37", outline="")
    if game_state.get("safe_solved", False):
        canvas.create_line(615, 320, 635, 340, fill="#4ade80", width=4) # green check mark
        canvas.create_text(590, 375, text="UNLOCKED", fill="#4ade80", font=("Consolas", 8, "bold"))
        
    # 4. Oak Door (x1=500, y1=80, x2=620, y2=280)
    canvas.create_rectangle(495, 75, 625, 275, fill="#1a120b", outline="#d4af37", width=3)
    # Door frame trim arch
    canvas.create_oval(495, 45, 625, 105, fill="#1a120b", outline="#d4af37", width=3)
    canvas.create_rectangle(495, 75, 625, 275, fill="#36220f", outline="")
    # Panels
    canvas.create_rectangle(515, 95, 605, 170, fill="#1c0f05", outline="#523214", width=2)
    canvas.create_rectangle(515, 185, 605, 260, fill="#1c0f05", outline="#523214", width=2)
    # Large lock plate
    canvas.create_rectangle(502, 168, 520, 195, fill="#8c7853", outline="#362c19")
    canvas.create_oval(507, 178, 515, 186, fill="#000") # Keyhole slot
    canvas.create_line(511, 186, 511, 192, fill="#000", width=2)
    
    # 5. Grandfather Clock (x1=20, y1=160, x2=80, y2=360)
    canvas.create_rectangle(15, 150, 85, 365, fill="#402010", outline="#111", width=2)
    # Clock Face
    canvas.create_oval(25, 160, 75, 210, fill="#ffeedd", outline="#d4af37", width=2)
    # Clock hands at 12:00
    canvas.create_line(50, 185, 50, 170, fill="#000", width=2)
    canvas.create_line(50, 185, 50, 175, fill="#000", width=2)
    # Pendulum window
    canvas.create_rectangle(30, 230, 70, 350, fill="#1a0d00", outline="#251206")
    # Pendulum rod and brass weight
    canvas.create_line(50, 230, 50, 300, fill="#d4af37", width=2)
    canvas.create_oval(40, 300, 60, 320, fill="#d4af37", outline="#ffeedd")

def draw_cyber_reactor(canvas, game_state):
    # Futuristic room walls (dark metallic grid)
    canvas.create_rectangle(0, 0, 700, 500, fill="#0b0f19", outline="")
    
    # Cyber panel borders
    for y in range(50, 500, 100):
        canvas.create_line(0, y, 700, y, fill="#1e293b", width=1)
    for x in range(100, 700, 150):
        canvas.create_line(x, 0, x, 500, fill="#1e293b", width=1)
        
    # Neon cyan tubes/cables along the bottom
    canvas.create_line(0, 460, 700, 460, fill="#00f0ff" if game_state.get("reactor_power", False) else "#005577", width=3)
    canvas.create_line(0, 470, 700, 470, fill="#d946ef" if game_state.get("reactor_power", False) else "#550066", width=2)
    
    # 1. Power Matrix Panel (x1=60, y1=120, x2=180, y2=260)
    canvas.create_rectangle(55, 115, 185, 265, fill="#1f2937", outline="#4b5563", width=3)
    # Wiring diagram background drawing
    canvas.create_line(70, 150, 170, 230, fill="#111827", width=4)
    canvas.create_line(70, 230, 170, 150, fill="#111827", width=4)
    # Status light
    p_status = game_state.get("reactor_power", False)
    light_color = "#22c55e" if p_status else "#ef4444"
    canvas.create_oval(110, 130, 130, 150, fill=light_color, outline="#fff", width=1)
    canvas.create_text(120, 250, text="GRID TERMINAL", fill="#9ca3af", font=("Consolas", 8, "bold"))
    
    # 2. Server Console (x1=250, y1=160, x2=420, y2=300)
    canvas.create_rectangle(240, 150, 430, 310, fill="#111827", outline="#00f0ff", width=2)
    # Screen display
    canvas.create_rectangle(250, 160, 420, 260, fill="#020617", outline="#1e293b")
    
    # Visual screens feedback
    if not game_state.get("reactor_power", False):
        canvas.create_text(335, 210, text="OFFLINE\nRESTORE POWER GRID", fill="#ef4444", font=("Consolas", 10, "bold"), justify=tk.CENTER)
    elif game_state.get("server_solved", False):
        canvas.create_text(335, 210, text="SYSTEM AUTHORIZED\nDOWNLOAD COMPLETED", fill="#22c55e", font=("Consolas", 10, "bold"), justify=tk.CENTER)
    else:
        canvas.create_text(335, 210, text="ENCRYPTION GATE ACTIVE\nAWAITING LINK...", fill="#eab308", font=("Consolas", 10, "bold"), justify=tk.CENTER)
        
    # Stand console keyboard slant
    canvas.create_polygon(230, 310, 440, 310, 460, 340, 210, 340, fill="#1e293b", outline="#00f0ff", width=1)
    canvas.create_rectangle(250, 318, 420, 332, fill="#0f172a") # keyboard segment
    
    # 3. Glass Containment Cylinder (x1=480, y1=140, x2=600, y2=340)
    canvas.create_rectangle(480, 130, 600, 150, fill="#374151", outline="#1f2937") # lid
    canvas.create_rectangle(480, 330, 600, 350, fill="#374151", outline="#1f2937") # base
    # Glass cylinder curves
    canvas.create_rectangle(485, 150, 595, 330, fill="#1e293b" if game_state.get("containment_open", False) else "#0f172a", outline="#4b5563")
    
    # Draw core if inside
    if not game_state.get("containment_open", False):
        # Semi-transparent glass shader glow
        canvas.create_rectangle(495, 160, 585, 320, fill="#0891b2", outline="")
        # Glowing Reactor Core
        canvas.create_oval(520, 210, 560, 270, fill="#f43f5e", outline="#ffffff", width=2)
        canvas.create_text(540, 240, text="CORE", fill="#ffffff", font=("Consolas", 8, "bold"))
    else:
        canvas.create_text(540, 240, text="EMPTY", fill="#4b5563", font=("Consolas", 11, "bold"))
        
    # Card Reader slot
    canvas.create_rectangle(462, 270, 478, 300, fill="#0f172a", outline="#a855f7")
    canvas.create_line(462, 285, 478, 285, fill="#ff0055", width=2)
    
    # 4. Blast Gate Door (x1=620, y1=80, x2=680, y2=380)
    canvas.create_rectangle(620, 70, 685, 390, fill="#1e293b", outline="#4b5563", width=3)
    # Horizontal lock bars
    canvas.create_rectangle(610, 120, 695, 150, fill="#4b5563", outline="#000")
    canvas.create_rectangle(610, 220, 695, 250, fill="#4b5563", outline="#000")
    canvas.create_rectangle(610, 320, 695, 350, fill="#4b5563", outline="#000")
    
    # Neon locked line
    gate_col = "#ef4444"
    if game_state.get("gate_powered", False):
        gate_col = "#22c55e"
    canvas.create_line(625, 75, 625, 385, fill=gate_col, width=4)

    # 5. Hologram Projector (x1=290, y1=380, x2=380, y2=430)
    canvas.create_oval(310, 400, 360, 420, fill="#1e293b", outline="#a855f7")
    if game_state.get("reactor_power", False):
        # Draw status lines floating
        canvas.create_text(335, 375, text="CORE: STABLE", fill="#00f0ff", font=("Courier", 8, "bold"))
        canvas.create_text(335, 360, text="GRID ACTIVE", fill="#00f0ff", font=("Courier", 8, "bold"))

def draw_paradox_chamber(canvas, game_state):
    # Deep astral space backdrop
    canvas.create_rectangle(0, 0, 700, 500, fill="#070312", outline="")
    
    # Draw simple vector stars
    stars = [(50, 40), (120, 80), (80, 420), (600, 70), (620, 430), (550, 390), (150, 350), (450, 450), (220, 30), (480, 20)]
    for sx, sy in stars:
        canvas.create_oval(sx, sy, sx+2, sy+2, fill="#ffffff", outline="")
        
    # Floating platform lines
    canvas.create_line(50, 420, 650, 420, fill="#3b0764", width=3)
    canvas.create_line(30, 440, 670, 440, fill="#1e1b4b", width=1)
    
    # 1. Laser Matrix grid box (x1=80, y1=200, x2=200, y2=340)
    canvas.create_rectangle(75, 195, 205, 345, fill="#1e1b4b", outline="#a855f7", width=2)
    # Laser source symbol
    canvas.create_oval(90, 260, 110, 280, fill="#ef4444", outline="#fff")
    # Visual laser routing hint lines
    canvas.create_line(110, 270, 190, 270, fill="#7f1d1d", dash=(2, 2))
    if game_state.get("laser_solved", False):
        canvas.create_text(140, 325, text="SYNCED", fill="#4ade80", font=("Consolas", 8, "bold"))
        
    # 2. Concentric Dial node (x1=500, y1=200, x2=620, y2=340)
    canvas.create_rectangle(495, 195, 625, 345, fill="#1e1b4b", outline="#a855f7", width=2)
    # Draw nesting rings indicators
    canvas.create_oval(520, 230, 600, 310, fill="", outline="#4b5563", width=2)
    canvas.create_oval(535, 245, 585, 295, fill="", outline="#4b5563", width=2)
    if game_state.get("rings_solved", False):
        canvas.create_text(560, 325, text="ALIGNED", fill="#4ade80", font=("Consolas", 8, "bold"))
        
    # 3. Floating Violet Crystal (x1=280, y1=40, x2=420, y2=180)
    # Diamond shape
    cx, cy = 350, 110
    canvas.create_polygon(cx, cy-50, cx+35, cy, cx, cy+50, cx-35, cy, fill="#c084fc", outline="#f472b6", width=2)
    # Crystal facets
    canvas.create_line(cx, cy-50, cx, cy+50, fill="#e879f9")
    canvas.create_line(cx-35, cy, cx+35, cy, fill="#e879f9")
    # Glow light effect
    canvas.create_oval(cx-60, cy-60, cx+60, cy+60, outline="#a855f7", width=1, dash=(4, 8))
    
    # 4. Central Swirling Time Portal Vortex (x1=260, y1=180, x2=440, y2=420)
    vx1, vy1 = 250, 190
    vx2, vy2 = 450, 390
    # Nested glowing ellipses
    canvas.create_oval(vx1, vy1, vx2, vy2, fill="#1e1b4b", outline="#a855f7", width=4)
    canvas.create_oval(vx1+15, vy1+15, vx2-15, vy2-15, fill="#311042", outline="#d946ef", width=3)
    canvas.create_oval(vx1+30, vy1+30, vx2-30, vy2-30, fill="#4c0519", outline="#f43f5e", width=2)
    # Portal Core
    canvas.create_oval(vx1+55, vy1+55, vx2-55, vy2-55, fill="#000", outline="#fff", width=1)
    
    # Interactive Console for password entry below the portal
    canvas.create_rectangle(300, 385, 400, 415, fill="#111827", outline="#d946ef")
    canvas.create_text(350, 400, text="[ ENTER KEYS ]", fill="#00f0ff", font=("Consolas", 9, "bold"))
    
    # Status rings glow
    if game_state.get("laser_solved", False):
        canvas.create_oval(vx1-10, vy1-10, vx2+10, vy2+10, outline="#38bdf8", width=2)
    if game_state.get("rings_solved", False):
        canvas.create_oval(vx1-20, vy1-20, vx2+20, vy2+20, outline="#eab308", width=2)
