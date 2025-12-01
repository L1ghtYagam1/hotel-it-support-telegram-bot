import logging
import re
from typing import Dict

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from config import ADMIN_IDS
from keyboards import HOTELS, CATEGORIES, TOPICS_BY_CATEGORY, create_inline_keyboard
from osticket_api import send_ticket_to_osticket
from states import Form
from storage import load_user_data_from_file, save_user_data_to_file


router = Router()

USER_DATA: Dict[str, Dict] = load_user_data_from_file()


def is_valid_email(email: str) -> bool:
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(email_regex, email) is not None


async def go_back(callback_query: CallbackQuery, state: FSMContext, step: str):
    try:
        await callback_query.message.delete()
    except Exception as e:
        logging.warning(f"Не удалось удалить сообщение: {e}")

    if step == "hotel":
        await callback_query.message.answer(
            "Выберите отель:",
            reply_markup=create_inline_keyboard(HOTELS.keys()),
        )
        await state.set_state(Form.hotel)
    elif step == "category":
        await callback_query.message.answer(
            "Выберите категорию:",
            reply_markup=create_inline_keyboard(CATEGORIES, back_button=True),
        )
        await state.set_state(Form.category)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user_id = str(message.from_user.id)
    is_admin = int(message.from_user.id) in ADMIN_IDS

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Создать заявку", callback_data="create_ticket")]
    ])
    if is_admin:
        keyboard.inline_keyboard.append(
            [InlineKeyboardButton(text="Отправить сообщение всем", callback_data="admin_broadcast")]
        )

    if user_id in USER_DATA:
        await message.answer("Вы уже зарегистрированы.", reply_markup=keyboard)
    else:
        await message.answer("Добро пожаловать! Введите ваш email.")
        await state.set_state(Form.email)


@router.callback_query(F.data == "create_ticket")
async def process_create_ticket(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.message.answer(
        "Выберите отель:", reply_markup=create_inline_keyboard(HOTELS.keys())
    )
    await state.set_state(Form.hotel)


@router.message(Form.email)
async def process_email(message: Message, state: FSMContext):
    email = message.text or ""
    if not is_valid_email(email):
        await message.answer("Некорректный email. Попробуйте снова.")
        return

    USER_DATA[str(message.from_user.id)] = {"email": email}
    save_user_data_to_file(USER_DATA)

    await message.answer(
        "Выберите отель:", reply_markup=create_inline_keyboard(HOTELS.keys())
    )
    await state.set_state(Form.hotel)


@router.callback_query(Form.hotel, F.data.in_(HOTELS.keys()))
async def process_hotel(callback_query: CallbackQuery, state: FSMContext):
    user_id = str(callback_query.from_user.id)
    USER_DATA.setdefault(user_id, {})["hotel"] = callback_query.data
    save_user_data_to_file(USER_DATA)

    await callback_query.message.answer(
        "Выберите категорию:",
        reply_markup=create_inline_keyboard(CATEGORIES, back_button=True),
    )
    await state.set_state(Form.category)


@router.callback_query(Form.category)
async def process_category(callback_query: CallbackQuery, state: FSMContext):
    if callback_query.data == "Назад":
        await go_back(callback_query, state, step="hotel")
        return

    if callback_query.data not in CATEGORIES:
        await callback_query.answer("Пожалуйста, выберите категорию из списка.", show_alert=True)
        return

    user_id = str(callback_query.from_user.id)
    USER_DATA.setdefault(user_id, {})["category"] = callback_query.data
    save_user_data_to_file(USER_DATA)

    await callback_query.message.answer(
        "Выберите тему:",
        reply_markup=create_inline_keyboard(
            TOPICS_BY_CATEGORY[callback_query.data], back_button=True
        ),
    )
    await state.set_state(Form.topic)


@router.callback_query(Form.topic)
async def process_topic(callback_query: CallbackQuery, state: FSMContext):
    if callback_query.data == "Назад":
        await go_back(callback_query, state, step="category")
        return

    user_id = str(callback_query.from_user.id)
    USER_DATA.setdefault(user_id, {})["topic"] = callback_query.data
    save_user_data_to_file(USER_DATA)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Назад", callback_data="back_to_topic"),
                InlineKeyboardButton(text="Отмена", callback_data="cancel_request"),
            ]
        ]
    )
    await callback_query.message.answer(
        "Введите текст вашей заявки:", reply_markup=keyboard
    )
    await state.set_state(Form.description)


@router.callback_query(Form.description, F.data == "back_to_topic")
async def back_to_topic(callback_query: CallbackQuery, state: FSMContext):
    user_id = str(callback_query.from_user.id)
    category = USER_DATA.get(user_id, {}).get("category")
    if not category:
        await callback_query.message.answer("Сначала выберите категорию.")
        await state.set_state(Form.category)
        return

    await callback_query.message.answer(
        "Выберите тему:",
        reply_markup=create_inline_keyboard(
            TOPICS_BY_CATEGORY[category], back_button=True
        ),
    )
    await state.set_state(Form.topic)


@router.callback_query(F.data == "cancel_request")
async def cancel_request(callback_query: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback_query.message.answer(
        "Заполнение заявки отменено. Начнём заново.\nВыберите отель:",
        reply_markup=create_inline_keyboard(HOTELS.keys()),
    )
    await state.set_state(Form.hotel)


@router.message(Form.description)
async def process_description(message: Message, state: FSMContext):
    user_id = str(message.from_user.id)
    user_data = USER_DATA.get(user_id, {})
    description = message.text or ""
    user_data["name"] = message.from_user.full_name

    success, result = await send_ticket_to_osticket(user_data, description)
    if success:
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Новая заявка", callback_data="new_request")]
            ]
        )
        await message.answer(f"Заявка отправлена. ID: {result}", reply_markup=keyboard)
    else:
        await message.answer(f"Не удалось отправить заявку: {result}")

    await state.clear()


@router.callback_query(F.data == "new_request")
async def new_request(callback_query: CallbackQuery, state: FSMContext):
    await callback_query.message.answer(
        "Выберите отель:", reply_markup=create_inline_keyboard(HOTELS.keys())
    )
    await state.set_state(Form.hotel)


@router.callback_query(F.data == "admin_broadcast")
async def admin_broadcast(callback_query: CallbackQuery, state: FSMContext):
    if callback_query.from_user.id not in ADMIN_IDS:
        await callback_query.answer("Нет прав.", show_alert=True)
        return

    await callback_query.message.answer("Введите текст сообщения для рассылки:")
    await state.set_state(Form.admin_message)


@router.message(Form.admin_message)
async def process_admin_message(message: Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("Нет прав.")
        await state.clear()
        return

    text = message.text or ""
    success, fail = 0, 0

    for user_id in USER_DATA.keys():
        if int(user_id) in ADMIN_IDS:
            continue
        try:
            await message.bot.send_message(user_id, f"📢 {text}")
            success += 1
        except Exception:
            fail += 1

    await message.answer(f"Рассылка завершена.\n✅: {success}\n❌: {fail}")
    await state.clear()


