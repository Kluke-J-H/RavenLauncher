import subprocess
import sys
import json

with open("config.json") as f:
    configs = json.load(f)
def run_exe(path,name):
    try:
        if path.endswith(".py"):
            # sys.executable points to the exact python interpreter running this script\
            configs["activity"] = name
            print(f"TRIGGERED {name}")
            with open("config.json", "w") as f:
                json.dump(configs, f, indent=4)
            subprocess.Popen([sys.executable, path])
        else:
            # For .exe or other executables
            subprocess.Popen(path)
    except Exception as e:
        print(e)
