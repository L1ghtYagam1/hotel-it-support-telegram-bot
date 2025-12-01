import logging
import re
from typing import Dict, Tuple

import aiohttp

from config import OSTICKET_API_KEY, OSTICKET_API_URL
from keyboards import CATEGORY_IDS


async def send_ticket_to_osticket(user_data: Dict, description: str) -> Tuple[bool, str]:
    ticket_data = {
        "alert": True,
        "autorespond": True,
        "source": "API",
        "name": user_data["name"],
        "email": user_data["email"],
        "subject": user_data["topic"],
        "message": f"Отель: {user_data['hotel']}\nОписание заявки:\n{description or 'Без текста'}",
        "topicId": CATEGORY_IDS.get(user_data["category"]),
    }

    headers = {"X-API-Key": OSTICKET_API_KEY, "Content-Type": "application/json"}
    logging.info(f"Отправляем JSON: {ticket_data}")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(OSTICKET_API_URL, headers=headers, json=ticket_data) as response:
                response_text = await response.text()
                response_status = response.status
                logging.info(f"Ответ от API: {response_status} - {response_text}")

                if response_status == 201:
                    ticket_id_match = re.search(r"\d+", response_text)
                    ticket_id = ticket_id_match.group(0) if ticket_id_match else "не указан"
                    return True, ticket_id
                return False, f"Ошибка {response_status}: {response_text}"
    except Exception as e:
        logging.error(f"Ошибка при отправке JSON: {e}")
        return False, f"Ошибка: {e}"


