import customtkinter as ctk
import json
import subprocess
import psutil
from PolyGlot.globals import run_exe
import sys
import json
title_labels = []
color_palette = []
current_offset = 0
# ---------------- CONFIG ----------------
with open("config.json") as f:
    configs = json.load(f)

title = configs["r_title"] + configs["local_ver"]
# ---------------- FUNCTIONS ----------------
def build_rainbow_title(parent, text, start_hex, end_hex):
    global color_palette, title_labels

    steps = 30

    def hex_to_rgb(hex_code):
        hex_code = hex_code.lstrip('#')
        return tuple(int(hex_code[i:i + 2], 16) for i in (0, 2, 4))

    def rgb_to_hex(rgb):
        cleaned_rgb = [int(max(0, min(255, c))) for c in rgb]
        return '#{:02x}{:02x}{:02x}'.format(*cleaned_rgb).upper()

    s_rgb = hex_to_rgb(start_hex)
    e_rgb = hex_to_rgb(end_hex)

    for i in range(steps):
        ratio = i / (steps - 1)
        r = s_rgb[0] + (e_rgb[0] - s_rgb[0]) * ratio
        g = s_rgb[1] + (e_rgb[1] - s_rgb[1]) * ratio
        b = s_rgb[2] + (e_rgb[2] - s_rgb[2]) * ratio
        color_palette.append(rgb_to_hex((r, g, b)))

    color_palette += color_palette[::-1]

    for char in text:
        label = ctk.CTkLabel(
            parent,
            text=char,
            font=("Segoe UI", 44, "bold")
        )
        label.pack(side="left")
        title_labels.append(label)

    animate_gradient()


def animate_gradient():
    global current_offset

    for i, label in enumerate(title_labels):
        color_idx = (current_offset + (i * 2)) % len(color_palette)
        label.configure(text_color=color_palette[color_idx])

    current_offset = (current_offset + 1) % len(color_palette)

    # Schedule the next update (50ms = 20fps)
    root.after(50, animate_gradient)

# def run_exe(path):
#     try:
#         if path.endswith(".py"):
#             # sys.executable points to the exact python interpreter running this script
#             subprocess.Popen([sys.executable, path])
#         else:
#             # For .exe or other executables
#             subprocess.Popen(path)
#     except Exception as e:
#         print(e)
def update_stats():
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent
    stats_label.configure(text=f"CPU: {cpu}% | RAM: {ram}%")
    # noinspection PyTypeChecker
    root.after(1000, update_stats)
def build_exe(parent, name, path, row, column, step, total_steps):
    # Colors: Purple to Blue
    start_hex = "#C512E5"
    end_hex = "#3C12E5"

    def hex_to_rgb(h):
        h = h.lstrip('#')
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    def rgb_to_hex(rgb):
        return '#{:02x}{:02x}{:02x}'.format(*[int(max(0, min(255, c))) for c in rgb]).upper()

    def get_text_color(rgb):
        return [c + (255 - c) * 0.75 for c in rgb]
    s_rgb = hex_to_rgb(start_hex)
    e_rgb = hex_to_rgb(end_hex)

    ratio = step / (total_steps - 1) if total_steps > 1 else 0
    current_rgb = [s_rgb[j] + (e_rgb[j] - s_rgb[j]) * ratio for j in range(3)]

    main_color = rgb_to_hex(current_rgb)
    hover_color = rgb_to_hex([c * 0.8 for c in current_rgb])

    themed_text = rgb_to_hex(get_text_color(current_rgb))

    button = ctk.CTkButton(
        parent,
        text=name,
        command=lambda: run_exe(path,name),
        text_color=themed_text,
        width=180,
        height=50,
        corner_radius=12,
        font=('Cascadia Code', 16),
        fg_color=main_color,
        hover_color=hover_color
    )
    button.grid(row=row, column=column, padx=20, pady=20, sticky="nsew")

# ---------------- APPEARANCE ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ---------------- WINDOW ----------------
root = ctk.CTk()
root.title(title)
root.geometry(configs["r_size"])

root.iconbitmap("packicon.ico")

# ---------------- LAYOUT ----------------
header = ctk.CTkFrame(root, fg_color="transparent")
header.pack(pady=25)

content = ctk.CTkFrame(root, fg_color="transparent")
content.pack(padx=30, pady=20, fill="both", expand=True)

# ---------------- HEADER ----------------
build_rainbow_title(header, "Raven Launcher","C512E5","3C12E5")

# ---------------- GRID CONFIG ----------------
for col in range(3):
    content.columnconfigure(col, weight=1)

# ---------------- BUTTONS ----------------

build_exe(content,"Changelog","Executables/changelog.py",0,1,1,2)
build_exe(content,"Activity","Executables/activity.py",1,1,2,2)
stats_label = ctk.CTkLabel(root, text="System: Loading...", font=("Segoe UI", 12))
stats_label.pack(side="bottom", pady=10)
update_stats()
# ---------------- UPDATE ----------------
startup = False
if not startup:
    startup = True
root.mainloop()
