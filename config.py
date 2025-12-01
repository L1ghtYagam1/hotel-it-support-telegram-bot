import os
from dotenv import load_dotenv


load_dotenv()


API_TOKEN = os.getenv("BOT_API_TOKEN", "").strip()
OSTICKET_API_URL = os.getenv("OSTICKET_API_URL", "").strip()
OSTICKET_API_KEY = os.getenv("OSTICKET_API_KEY", "").strip()

# Список ID админов (через запятую в переменной окружения, например: 111,222,333)
_admins_raw = os.getenv("BOT_ADMIN_IDS", "")
ADMIN_IDS = [int(x) for x in _admins_raw.replace(" ", "").split(",") if x]


if not API_TOKEN:
    raise RuntimeError("Не задан BOT_API_TOKEN в .env или переменных окружения")


