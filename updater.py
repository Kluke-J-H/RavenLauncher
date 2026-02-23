import customtkinter as ctk
import requests
import threading
import os
import shutil
import time
import json

# --- THE DOWNLOAD LOGIC ---
def remove_files():
    with open("PolyGlot/config.json") as f:
        configs = json.load(f)
    username = configs["user"]
    user_id = configs["true_id"]
    shutil.rmtree("PolyGlot")
    os.rename("server_build", "PolyGlot")
    with open("PolyGlot/config.json") as f:
        configs_new = json.load(f)
    configs_new["user"] = username
    configs_new["true_id"] = user_id
    with open("PolyGlot/config.json", "w") as f:
        json.dump(configs_new, f, indent=4)
def start_download_thread(url, save_path, bar, label, root):
    def run(): # Holy Nest
        try:
            response = requests.get(url, stream=True, timeout=15, allow_redirects=True)
            total_size = response.headers.get('content-length')

            if total_size is None:
                print("Warning: No Content-Length header. Bar will pulse.")
                root.after(0, bar.configure, {"mode": "indeterminate"})
                root.after(0, bar.start)
                total_size = 0
            else:
                total_size = int(total_size)
                root.after(0, bar.configure, {"mode": "determinate"})

            downloaded = 0
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=1024 * 16):  # 16KB chunks
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

                        if total_size > 0:
                            percent = downloaded / total_size

                            root.after(0, lambda p=percent: bar.set(p))
                            mb_text = f"{downloaded / 1048576:.2f}MB / {total_size / 1048576:.2f}MB"
                            root.after(0, lambda t=mb_text: label.configure(text=t))
                            root.after(0, root.update_idletasks)

            if total_size == 0: root.after(0, bar.stop)
            root.after(0, lambda: bar.set(1.0))
            remove_files()
            root.after(0, lambda: label.configure(text="Complete! Please Re-Open the Launcher!"))
            time.sleep(2)
            root.destroy()

        except Exception as e:
            root.after(0, lambda: label.configure(text=f"Error: Connection Lost"))
            print(f"Detailed Error: {e}")

    threading.Thread(target=run, daemon=True).start()


# --- STANDALONE WINDOW SETUP ---
root = ctk.CTk()
root.title("File Downloader")
root.geometry("400x200")

# UI Elements
title_lbl = ctk.CTkLabel(root, text="Downloading System Update", font=("Segoe UI", 16, "bold"))
title_lbl.pack(pady=(20, 10))

progress_bar = ctk.CTkProgressBar(root, width=300)
progress_bar.set(0)  # Start at 0%
progress_bar.pack(pady=10)

status_label = ctk.CTkLabel(root, text="Waiting to start...", font=("Segoe UI", 12))
status_label.pack(pady=5)

# --- START ---
TARGET_URL = "https://file-examples.com/wp-content/storage/2017/02/zip_2MB.zip" # !UPDATE
TARGET_PATH = "update.zip"

root.after(1000, lambda: start_download_thread(TARGET_URL, TARGET_PATH, progress_bar, status_label, root))
root.mainloop()