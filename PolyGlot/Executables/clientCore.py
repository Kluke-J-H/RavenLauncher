import threading
import socket
import json
import random

SERVER_IP = "127.0.0.1"
PORT = 5555 # Placeholder
with open("config.json") as r:
    configs = json.load(r)
class Client:
    def __init__(self):
        self.requested_id = None
        self.on_message = None
        self.old_message = None
        self.old_name = None
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.true_id = configs["true_id"]
    def connect(self):
        try:
            self.client_socket.connect((SERVER_IP, PORT))

            # Start the background thread to listen for messages
            thread = threading.Thread(target=self.receive_message, daemon=True)
            thread.start()
        except Exception as e:
            # display_message("System", "Server unresponsive, did the IT team hwk slime the ip address?", "None")
            # display_message("System", f"Full Error Log: {e}", "None")
            # display_message("Kluke", "If this issue persists, contact me at hil0019@camhigh.vic.edu.au", "None")
            print(f"Connection error: {e}")

    def receive_message(self):
        buffer = ""
        while True:
            try:
                raw = self.client_socket.recv(4096).decode()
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

                    if packet["type"] == "chat":
                        if self.on_message:
                            print("tripped self.on_message")
                            self.on_message(packet["payload"]["name"],
                                            packet["payload"]["message"],
                                            packet["payload"]["id"])
                    elif packet["type"] == "id_request":
                        print("Received ID response from server!")
                        self.true_id = packet["id"]
                        configs["true_id"] = self.true_id
                        with open("config.json", "w") as f:
                            json.dump(configs, f, indent=4)
                        if self.on_message:
                            self.on_message("System", "Your User ID has been processed!", "#880808")
                        self.send_chat(self.old_name,self.old_message)
            except Exception as e:
                print("Receive error:", e)
                break
    def send_chat(self, name, message):
        print("CALLED!!!!")
        self.old_message = message
        self.old_name = name
        if self.true_id:
            self.send_packet({
                "type": "chat",
                "payload": {
                    "name": name,
                    "message": message,
                    "id": self.true_id
                }
            })
            if self.on_message:
                self.on_message("You", message, self.true_id)
        else:
            self.requested_id = "#" + "".join([random.choice('89ABCDEF') for _ in range(6)])
            self.send_packet({
                "type": "id_request",
                "payload": {
                    "id": self.requested_id
                }
            })
            if self.on_message:
                self.on_message("System", "Your User ID is being processed!", "#880808")


    def send_packet(self, packet):
        self.client_socket.sendall((json.dumps(packet) + "\n").encode())