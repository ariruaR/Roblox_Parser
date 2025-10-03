from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

start_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Запустить парсер", callback_data="run_parser"),
            InlineKeyboardButton(text="Запустить мониторинг", callback_data="run_monitoring"),
            InlineKeyboardButton(text="Получить историю по конкретной игре за последние 24 часа",  callback_data='last24h_history')
        ]
    ]
)