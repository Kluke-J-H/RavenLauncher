# ---------------- CLIENT ----------------
import customtkinter as ctk
import json
import socket
import threading
import re
import random
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from PolyGlot.Executables.clientCore import Client

SERVER_IP = "127.0.0.1"
PORT = 5555

# ---------------- CONFIG ----------------
script_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(script_dir, "..", "config.json")
icon_path = os.path.join(script_dir, "..", "packicon.ico")
root = ctk.CTk()
with open(config_path) as f:
    configs = json.load(f)
title = configs["c_title"] + configs["local_ver"]
name = configs["user"]
# ---------------- FUNCTIONS ----------------

def send_message(event=None):
    name = name_ent.get()
    msg = entry.get()
    if msg.strip():
        client.send_chat(name, msg)
        entry.delete(0, "end")

def display_message(sender, msg, true_id):
    try:
        root.after(0, lambda: _ui_display_message(sender, msg, true_id))
    except:
        return


def limit_name_length(P):
    if len(P) <= 54:
        return True
    else:
        root.bell()
        return False

def _ui_display_message(sender, msg, true_id):
    messages.configure(state="normal")
    tag = true_id
    try:
        messages.tag_config(tag, foreground=tag)
    except:
        messages.insert("end","Server: ", "#880808")
        messages.insert("end", f"You, in one way or another, spoofed your id. This means you (likely) went into configs and changed it manually. Great job, very hackerman. Unfortunately, That's not going to work. Feel free to remove it and have the server generate a new one.\n", "msg_tag")
        return
    messages.tag_config("msg_tag", foreground="#FFFFFF")  # Fixed tag name match

    final_message = re.sub(r"\(true_user_id:.*?\)", "", msg).strip()

    messages.insert("end", f"{sender}: ", tag)
    messages.insert("end", f"{final_message}\n", "msg_tag")
    messages.configure(state="disabled")
    messages.see("end")

client = Client()
client.on_message = display_message
client.connect()
# ---------------- APPEARANCE ----------------
ctk.set_appearance_mode("dark")  # "light" or "system"
ctk.set_default_color_theme("blue")  # blue / green / dark-blue

# ---------------- WINDOW ----------------
root.title(title)
root.geometry(configs["c_size"])
root.iconbitmap(icon_path)

# ---------------- LAYOUT ----------------
vcmd = (root.register(limit_name_length), '%P')
name_frame = ctk.CTkFrame(root)
name_frame.pack(fill="x", padx=10, pady=10)
ctk.CTkLabel(name_frame, text="Name:", width=60).pack(side="left")
name_ent = ctk.CTkEntry(name_frame, validate="key", validatecommand=vcmd)
name_ent.pack(side="left", fill="x", expand=True, padx=(0, 10))

messages = ctk.CTkTextbox(root, wrap="word", state="disabled")
messages.pack(fill="both", expand=True, padx=10, pady=10)

input_frame = ctk.CTkFrame(root)
input_frame.pack(fill="x", padx=10, pady=10)

entry = ctk.CTkEntry(input_frame)
entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
name_ent.insert("end",name)
send_btn = ctk.CTkButton(input_frame, text="Send", command=send_message, width=80)
send_btn.pack(side="right")
entry.bind("<Return>", send_message)
root.mainloop()