# ============================================
# ذخیره‌سازی داده‌ها
# ============================================
import json
import os

DATA_FILE = "user_data.json"

def load_data():
    """loading data from json file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"user_states": {}, "tasks": {}}

def save_data(data):
    """saveing data to json file"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
