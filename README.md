## Телеграм‑бот для создания заявок в osTicket (aiogram v3)

Бот позволяет сотрудникам создавать заявки в системе osTicket через Telegram, а администраторам — делать рассылку сообщений всем пользователям. Код структурирован на модули и использует **aiogram v3**.

---

### 1. Функционал бота

- **Регистрация по e‑mail**
  - При первом `/start` бот просит e‑mail, проверяет формат и сохраняет его в `data/user_data.json`.
  - При повторном `/start` пишет, что пользователь уже зарегистрирован.

- **Создание заявки**
  - Кнопка **«Создать заявку»**.
  - Выбор **отеля** из списка.
  - Выбор **категории** и **темы** (темы зависят от категории).
  - Ввод **описания** проблемы.
  - Отправка заявки в **osTicket** через API:
    - имя пользователя, e‑mail;
    - отель, тема, описание;
    - `topicId` берётся из словаря `CATEGORY_IDS`.
  - При успехе бот показывает **ID заявки** и кнопку **«Новая заявка»**.

- **Навигация**
  - Кнопка **«Назад»** для возврата на предыдущий шаг (от отеля к категории, от категории к теме и т.д.).
  - Кнопка **«Отмена»** на шаге описания — прерывает создание заявки и возвращает к выбору отеля.

- **Админ‑рассылка**
  - Пользователи, чьи Telegram ID указаны в `BOT_ADMIN_IDS`, видят кнопку **«Отправить сообщение всем»**.
  - После ввода текста бот рассылает сообщение всем пользователям (кроме админов) и показывает статистику отправки.

---

### 2. Структура проекта

- `main.py` — точка входа, запуск бота (Bot + Dispatcher + Router).
- `config.py` — загрузка настроек из переменных окружения (`.env`), список админов.
- `states.py` — определения состояний FSM (`Form`: email, hotel, category, topic, description, admin_message).
- `storage.py` — загрузка/сохранение пользовательских данных в `data/user_data.json`.
- `keyboards.py` — константы (отели, категории, темы) и функции для создания inline‑клавиатур.
- `osticket_api.py` — отправка заявок в osTicket через API (`aiohttp`).
- `handlers.py` — все хендлеры команд, callback‑кнопок и сообщений.
- `requirements.txt` — список Python‑зависимостей.
- `data/` — каталог с `user_data.json` (создаётся автоматически, добавьте его в `.gitignore`).

---

### 3. Требования

- Python **3.10+**
- Доступ в интернет (Telegram API и osTicket API)
- Токен Telegram‑бота (BotFather)
- URL и API‑ключ osTicket

---

### 4. Установка на Debian 12

#### 4.1. Установка системных пакетов

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

#### 4.2. Получение кода

Клонировать репозиторий:

```bash
cd /opt
git clone https://github.com/ВАШ_ЛОГИН/ИМЯ_РЕПОЗИТОРИЯ.git tg-bot
cd tg-bot
```

Или скопировать файлы проекта в нужную директорию (например, `/opt/tg-bot`) и перейти туда:

```bash
cd /opt/tg-bot
```

#### 4.3. Виртуальное окружение и зависимости

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

### 5. Настройка `.env`

В корне проекта создайте файл `.env`:

```env
BOT_API_TOKEN=ТОКЕН_ОТ_BOTFATHER
OSTICKET_API_URL=https://osticket.ukprovence.ru/api/tickets.json
OSTICKET_API_KEY=ВАШ_OSTICKET_API_KEY
BOT_ADMIN_IDS=455587587,5026580559,100136652
```

- `BOT_API_TOKEN` — токен Telegram‑бота.
- `OSTICKET_API_URL` — URL API osTicket.
- `OSTICKET_API_KEY` — API‑ключ osTicket.
- `BOT_ADMIN_IDS` — список Telegram ID администраторов, через запятую.

Модуль `config.py` автоматически подтянет эти значения через `python-dotenv`.

---

### 6. Запуск бота вручную

```bash
cd /opt/tg-bot
source venv/bin/activate
python main.py
```

Если всё настроено правильно, бот начнёт опрашивать Telegram и будет готов к работе.

---

### 7. Автозапуск через systemd (опционально)

Создайте сервисный файл, например `/etc/systemd/system/tg-bot.service`:

```ini
[Unit]
Description=Telegram Support Bot
After=network.target

[Service]
Type=simple
User=botuser
WorkingDirectory=/opt/tg-bot
Environment="PYTHONUNBUFFERED=1"
EnvironmentFile=/opt/tg-bot/.env
ExecStart=/opt/tg-bot/venv/bin/python main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Создайте системного пользователя и назначьте ему права на каталог проекта:

```bash
sudo adduser --system --group botuser
sudo chown -R botuser:botuser /opt/tg-bot
```

Активируйте и запустите сервис:

```bash
sudo systemctl daemon-reload
sudo systemctl enable tg-bot.service
sudo systemctl start tg-bot.service
sudo systemctl status tg-bot.service
```

Логи:

```bash
journalctl -u tg-bot.service -f
```

---

### 8. Обновление кода и зависимостей

```bash
cd /opt/tg-bot
source venv/bin/activate
git pull            # если используется GitHub
pip install --upgrade -r requirements.txt
sudo systemctl restart tg-bot.service
```

---

### 9. Быстрая проверка работы

1. Запустите бота (`python main.py` или через `systemd`).
2. Откройте диалог с ботом в Telegram.
3. Отправьте `/start`.
4. Введите e‑mail, затем последовательно:
   - выберите отель;
   - выберите категорию;
   - выберите тему;
   - введите описание.
5. Убедитесь, что заявка появилась в osTicket и бот вернул ID заявки.


