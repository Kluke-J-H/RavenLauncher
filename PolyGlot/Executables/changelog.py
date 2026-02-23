# ---------------- CLIENT ----------------
import customtkinter as ctk
import json
import socket
import threading
import re
import random
import os
SERVER_IP = "127.0.0.1"
PORT = 5555 # Placeholder
lines = []
# ---------------- CONFIG ----------------
script_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(script_dir, "..", "config.json")
icon_path = os.path.join(script_dir, "..", "packicon.ico")
root = ctk.CTk()
title_labels = []
color_palette = []
current_offset = 0
line_tags = []
line_color_palette = []
line_offset = 0
with open(config_path) as f:
    configs = json.load(f)
title = configs["l_title"] + configs["local_ver"]
name = configs["user"]
# ---------------- FUNCTIONS ----------------
requested_id = None
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)


def connect():
    try:
        client_socket.connect((SERVER_IP, PORT))

        # Start the background thread to listen for messages
        thread = threading.Thread(target=receive_message, daemon=True)
        thread.start()
        send_packet({
            "type": "changelog"
        })
        print("PACKET SENT")
    except Exception as e:
        print(f"Connection error: {e}")

def receive_message():
    buffer = ""
    while True:
        try:
            raw = client_socket.recv(4096).decode("utf-8")
            if not raw:
                break
            buffer += raw
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if not line.strip():
                    continue
                try:
                    packet = json.loads(line)
                except Exception as e:
                    print("JSON decode error:", e, "line:", line)
                    continue

                if packet["type"] == "changelog":
                    # info = (packet["payload"]["info"])
                    # display_message(info)
                    print(f"RECIEVED changelog: {packet}")
                    payload = packet["payload"]
                    versions = {
                        k: v for k, v in payload.items()
                        if k != configs["local_ver"]
                    }
                    newest = '\n'.join(payload[configs["local_ver"]])
                    lines.append(newest+'\n')
                    for i in versions:
                        formatted = '\n'.join(payload[i])
                        lineAddedFormat = f'----------------------------------------{i}---------------------------------------\n'+ formatted
                        lines.append(lineAddedFormat+'\n')
                    display_message('\n'.join(lines))
                    print("•".encode("utf-8"))
                    print("â€¢".encode("utf-8"))


        except Exception as e:
            print("Receive error:", e)
            break

def hex_to_rgb(hex_code):
    hex_code = hex_code.lstrip('#')
    return tuple(int(hex_code[i:i + 2], 16) for i in (0, 2, 4))
def rgb_to_hex(rgb):
    cleaned_rgb = [int(max(0, min(255, c))) for c in rgb]
    return '#{:02x}{:02x}{:02x}'.format(*cleaned_rgb).upper()
def send_packet(packet):
    client_socket.sendall((json.dumps(packet) + "\n").encode())

def _ui_display_message(message):
    messages.configure(state="normal")
    messages.delete("1.0", "end")
    line_tags.clear()
    lines = message.splitlines()

    for i, line in enumerate(lines):
        tag = f"line_{i}"
        line_tags.append(tag)

        messages.insert("end", line + "\n", tag)
        messages.tag_config(tag)

    messages.configure(state="disabled")

    animate_line_gradient()


def animate_line_gradient():
    global line_offset

    if not line_tags:
        return

    for i, tag in enumerate(line_tags):
        color_index = (line_offset + i * 2) % len(line_color_palette)
        messages.tag_config(tag, foreground=line_color_palette[color_index])

    line_offset = (line_offset + 1) % len(line_color_palette)
    root.after(60, animate_line_gradient)

def build_line_palette(start_hex, end_hex, steps=30):

    s = hex_to_rgb(start_hex)
    e = hex_to_rgb(end_hex)

    palette = []
    for i in range(steps):
        t = i / (steps - 1)
        r = s[0] + (e[0] - s[0]) * t
        g = s[1] + (e[1] - s[1]) * t
        b = s[2] + (e[2] - s[2]) * t
        palette.append(rgb_to_hex((r, g, b)))

    return palette + palette[::-1]


def build_rainbow_title(parent, text, start_hex, end_hex):
    global color_palette, title_labels
    steps = 30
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

def display_message(message):
    root.after(0, lambda: _ui_display_message(message))

# ---------------- APPEARANCE ----------------
ctk.set_appearance_mode("dark")  # "light" or "system"
ctk.set_default_color_theme("blue")  # blue / green / dark-blue

# ---------------- WINDOW ----------------
root.title(title)
root.geometry(configs["l_size"])
root.iconbitmap(icon_path)

# ---------------- LAYOUT ----------------
header = ctk.CTkFrame(root, fg_color="transparent")
header.pack(pady=25)
build_rainbow_title(header, f"Version {configs['local_ver']} Changelog","C512E5","3C12E5")
messages = ctk.CTkTextbox(
    root,
    wrap="word",
    state="disabled",
    font=("Cascadia Code", 14)
)

messages.pack(fill="both", expand=True, padx=10, pady=10)
connect()
line_color_palette = build_line_palette("#C512E5", "#3C12E5")
root.mainloop()