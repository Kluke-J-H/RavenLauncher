import socket
import threading
import json
import random
import sqlite3
import sys
from importlib.metadata import version

blacklist = ['owner','admin','system','mod','kookaburra']
sequence = "Kookaburra-345-221-259-283-000-125"
clients = []
with open("changelog.json", "r", encoding="utf-8") as f:
    changelog = json.load(f)

with open("id_list.json", "r") as f:
    valid_ids_dict = json.load(f)
    valid_ids_set = set(valid_ids_dict.values())
def broadcast(data, conn):
    global clients
    for c in clients:
        if c != conn:
            try:
                print("data")
                c.sendall(data)
            except:
                clients.remove(c)

def process_server(port):
    try:
        if 1 < int(port) < 65565:
            return int(port)
    except Exception as e:
        print(e)
        return False

def refinement(packet):
    is_developer = False
    global valid_ids_set
    try:
        payload = packet["payload"]
        name = payload["name"]
        real_id = payload["id"]
        message = payload["message"]
    except KeyError:
        return None
    for item in blacklist:
        if name.lower() == item:
            name = 'Unc'
    if name[:34] == sequence:
        name = name[34:]
        real_id = "#880808"
        is_developer = True
    if not is_developer and real_id not in valid_ids_set:
        real_id = "#7F7F7F"
        message = "This user tried to spoof their id. This fool. This absolute lunatic."
    payload["name"] = name
    payload["message"] = message
    payload["id"] = real_id
    return (json.dumps(packet) + "\n").encode()
def init_db():
    conn = sqlite3.connect("chat_history.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            message TEXT,
            true_id TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def save_message(sender, message, id):
    conn = sqlite3.connect('chat_history.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO chat_logs (sender, message, true_id) VALUES (?, ?, ?)", (sender, message, id))
    cursor.execute("""
        DELETE FROM chat_logs
        WHERE id NOT IN (
            SELECT id FROM chat_logs
            ORDER BY id DESC
            LIMIT 50
        )
    """)
    conn.commit()
    conn.close()


def get_chat_history(limit=50):
    conn = sqlite3.connect('chat_history.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sender, message, true_id FROM (
            SELECT id, sender, message, true_id FROM chat_logs
            ORDER BY id DESC LIMIT ?
        ) ORDER BY id ASC
    """, (limit,))
    history = cursor.fetchall()
    conn.close()
    return history
def get_port_and_server():
    with open("config.json", "r") as f:
        config = json.load(f)
    port,server = int(config["port"]), config["server_ip"]
    return [port,server]
def verify_id(real_id):
    try:
        with open("id_list.json", "r") as f:
            data = json.load(f)
            existing_ids = set(data.values())
    except (FileNotFoundError, json.JSONDecodeError):
        existing_ids = set()
    while real_id in existing_ids:
        real_id = "#" + "".join([random.choice('89ABCDEF') for _ in range(6)])
    return real_id
def save_id(final_id):
    file_path = "id_list.json"
    with open(file_path, "r") as f:
        data = json.load(f)
    next_index = len(data) + 1
    new_key = f"realid{next_index}"
    data[new_key] = final_id
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)

def handle_client(conn, addr):
    print(f"[+] Connected: {addr}")
    clients.append(conn)
    try:
        history = get_chat_history(20)
        for sender, msg, realid in history:
            sync_msg = json.dumps({
                "type": "chat",
                "payload": {
                    "name": sender,
                    "message": msg,
                    "id": realid
                }
            })
            conn.sendall((sync_msg+ "\n").encode())
    except Exception as e:
        print(f"[-] History Sync Error: {e}")
    buffer = ""
    try:
        while True:
            data = conn.recv(4096).decode()
            if not data:break
            buffer += data
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                packet = json.loads(line)
                if packet["type"] == "chat":
                    refined = refinement(packet)
                    if refined:
                        broadcast(refined, conn)

                        server_payload = json.loads(refined)["payload"]
                        save_message(
                            server_payload["name"],
                            server_payload["message"],
                            server_payload["id"]
                        )
                elif packet["type"] == "id_request":
                    print("id checked!!!")
                    requested_id = packet["payload"]["id"]
                    checked_id = verify_id(requested_id)
                    save_id(checked_id)
                    valid_ids_set.add(checked_id)
                    response = {
                        "type": "id_request",
                        "id": checked_id
                    }
                    conn.sendall((json.dumps(response) + "\n").encode())
                    print((json.dumps(response) + "\n").encode())
                elif packet["type"] == "changelog":
                    conn.sendall((json.dumps({
                        "type": "changelog",
                        "payload": changelog["payload"]
                    }) + "\n").encode())
                elif packet["type"] == "heartbeat":
                    payload = packet["payload"]
                    broadcast((json.dumps({
                        "type": "heartbeat",
                        "payload": {
                            "user": payload["user"],
                            "version": payload["version"],
                            "activity": payload["activity"]
                        }
                    })+"\n" ).encode(),conn)
    except Exception as e:
        print(f"[-] Error with {addr}: {e}")
    finally:
        print(f"[-] Disconnected: {addr}")
        clients.remove(conn)
        conn.close()
def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    display_port = 5555
    try:
        processID = process_server(sys.argv[1])
        server.bind(("127.0.0.1",processID))
        display_port = processID
    except Exception as e:
        print(e)
        server.bind((get_port_and_server()[1], get_port_and_server()[0]))
        display_port = get_port_and_server()[0]
    server.listen()
    print(f"[SERVER] Listening on {display_port}...")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
        thread.start()

if __name__ == "__main__":
    main()
    input("Press Enter to exit...")