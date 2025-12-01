from aiogram.fsm.state import StatesGroup, State


class Form(StatesGroup):
    email = State()
    hotel = State()
    category = State()
    topic = State()
    description = State()
    admin_message = State()


