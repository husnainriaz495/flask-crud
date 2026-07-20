#no use now as i db is here


import json
import os
import threading

write_lock = threading.Lock()


def load_json(file_path, fallback):
    if not os.path.exists(file_path):
        return fallback

    with open(file_path, "r") as f:
        raw = f.read().strip()
        if not raw:            
            return fallback
        return json.loads(raw)


def save_json(file_path, data):
    with write_lock:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w") as f:
            json.dump(data, f, indent=2)