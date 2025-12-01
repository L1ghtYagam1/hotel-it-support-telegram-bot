import json
import os
from typing import Dict, Any


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

USER_DATA_FILE = os.path.join(DATA_DIR, "user_data.json")


def load_user_data_from_file() -> Dict[str, Any]:
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}


def save_user_data_to_file(user_data: Dict[str, Any]) -> None:
    data_to_save = {
        user_id: {"email": data.get("email")}
        for user_id, data in user_data.items()
        if "email" in data
    }
    with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data_to_save, f, ensure_ascii=False, indent=4)


