from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


CATEGORIES = ["1С бухгалтерия", "Битрикс24", "Вопросы по 1С Отель", "Заявка IT Отдел"]

CATEGORY_IDS = {
    "1С бухгалтерия": 14,
    "Битрикс24": 12,
    "Вопросы по 1С Отель": 11,
    "Заявка IT Отдел": 2,
}

TOPICS_BY_CATEGORY = {
    "1С бухгалтерия": [
        "Не работает выгрузка",
        "Учётная запись",
        "Базы 1С Бухгалтерия",
        "Формы/Справочники 1С",
        "Юр. Лица",
        "Долгий отклик программы",
        "Другая проблема",
    ],
    "Битрикс24": ["Телефония Б24", "Битрикс 24"],
    "Вопросы по 1С Отель": [
        "Горничные 1С",
        "Учётные записи",
        "Групповая бронь 1С",
        "База Знаний",
        "Базы 1С",
        "Долгий отклик программы",
        "Курортный сбор",
        "Категории номеров 1С",
        "Лицевые Счета/Фолио",
        "Настройки Отчёта 1С",
        "Неверная интеграция 1С",
        "Нвый Отель",
        "Новый Отчёт 1С",
        "Обучение",
        "Печатные формы 1С",
        "Программа лояльности",
        "Тарифы/Пакеты/Услуги",
        "Формы/Справочники 1С",
        "Эквайринг",
        "Юр.Лица",
        "Интеграция 1С",
        "Для Подрядчиков 1С ТЗ",
    ],
    "Заявка IT Отдел": [
        "EMAIL",
        "EXCEL",
        "Видеонаблюдение",
        "Заказы Техники и т.д.",
        "Настройка оборудования",
        "TV",
        "Сайт",
        "Замки/Ключи",
        "WIFI",
        "Камеры",
        "Принтер",
        "Настройка Оборудования",
        "Новое рабочее место",
        "Облако",
        "ККМ",
        "МЧД",
        "Настройка приложений",
        "Обновление ПО",
        "Оборудование",
        "Тех.Помещения",
        "Телефония",
        "Учётные Записи",
        "ЭЦП",
    ],
}

HOTELS = {
    "Офис": "Офис",
    "Garden Hills": "Garden Hills",
    "Grand Gallery": "Grand Gallery",
    "Архитектор": "Архитектор",
    "Emerald": "Emerald",
    "Chalet": "Chalet",
    "8Avenue": "8Avenue",
    "Верещагинская дача": "Верещагинская дача",
    "Red Wood": "Red Wood",
    "Villa": "Villa",
    "Il Punto": "Il Punto",
    "Малекон": "Малекон",
    "Central Residence": "Central Residence",
    "Snega": "Snega",
    "Академия": "Академия",
    "Аркадия": "Аркадия",
}


def create_inline_keyboard(options, back_button: bool = False) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(row_width=2)
    buttons = [InlineKeyboardButton(text=str(option), callback_data=str(option)) for option in options]
    if buttons:
        keyboard.add(*buttons)
    if back_button:
        keyboard.add(InlineKeyboardButton(text="Назад", callback_data="Назад"))
    return keyboard


