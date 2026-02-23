import tkinter as tk
import os
import socket
import subprocess

def get_wifi_ssid(): # Stolen fresh from stack overflow
    try:
        output = subprocess.check_output(
            ["netsh", "wlan", "show", "interfaces"],
            stderr=subprocess.DEVNULL,
            text=True
        )
        for line in output.splitlines():
            if "SSID" in line and "BSSID" not in line:
                return line.split(":", 1)[1].strip()
    except subprocess.CalledProcessError:
        pass
    return None

ssid = get_wifi_ssid()
print(ssid or "Not connected to Wi-Fi")

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    return ip

root = tk.Tk()
root.geometry("220x200")
root.title("QLHraptor")
PORT_PLACEHOLDER = "Port:"
SERVER_PLACEHOLDER = "Server:"

port_query = tk.Entry(root)
port_query.insert(0, PORT_PLACEHOLDER)
port_query.pack(pady=0, padx=20)
server_query = tk.Entry(root)
server_query.insert(0, SERVER_PLACEHOLDER)
server_query.pack(pady=5, padx=20)

def clear_placeholder(event):
    if port_query.get() == PORT_PLACEHOLDER:
        port_query.delete(0, tk.END)
    elif server_query.get() == SERVER_PLACEHOLDER:
        server_query.delete(0, tk.END)
def restore_placeholder(event):
    if not port_query.get():
        port_query.insert(0, PORT_PLACEHOLDER)
def log(msg):
    response_box.insert(tk.END, msg + "\n")
    response_box.see(tk.END)
port_query.bind("<FocusIn>", clear_placeholder)
port_query.bind("<FocusOut>", restore_placeholder)
response_box = tk.Text(root,borderwidth=9)
text = "Invalid Port Range"
def launch_server(port):
    try:
        real_port = int(port)
    except ValueError:
        log("Port must be a number")
        return

    if not 1 < real_port < 65535:
        log("Invalid Port Range")
        log("Port must be greater than 1")
        log("Port must be less than 65535")
        return

    try:
        subprocess.Popen(
            ["python", "server.py", str(real_port)],
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )

        log("Server Opened on:")
        log(f"PORT: {real_port}")
        log(f"SERVER: {get_local_ip()}")
        log(f"This server will only work on network:\n{get_wifi_ssid()}")

    except Exception as e:
        log("MASSIVE ERROR")
        log(f"Error: {e}")
        log("-10 social credit")


launch = tk.Button(root,text="Launch",command=lambda: launch_server(port_query.get()))
launch.pack(fill="x", expand=True, padx=(10, 10))
response_box.pack(fill="x", expand=True, padx=(10, 10))

root.mainloop()