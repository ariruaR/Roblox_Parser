import asyncio
import logging

from aiogram import Bot, Dispatcher, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command, StateFilter

from bot.components.keyboard import start_kb

from script.main import RobloxGamesParser, RobloxGamesMonitor

class ParserState(StatesGroup):
    wait_start = State()
    wait_finish = State()
    run_parser = State()

parser = RobloxGamesParser()
monitoring = RobloxGamesMonitor()
# Включаем логирование
logging.basicConfig(level=logging.INFO)

# === Укажи сюда свой токен ===
TOKEN = "6092605742:AAF4QZ97y_OAkLKJYRKxzlXutlqSOqo8O5U"

# Создаем объекты
bot = Bot(token=TOKEN)
dp = Dispatcher()


# --- Хэндлер команды /start ---
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(f"Привет! {message.from_user.first_name}", reply_markup=start_kb)

@dp.callback_query(F.data == 'run_parser')
async def run_parser(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Введите количество страниц для парсинга, по умолчанию 1, игр на странице 660")
    await state.set_state(ParserState.wait_start)

@dp.message(StateFilter(ParserState.wait_start))
async def wait_start(message: Message, state: FSMContext):
    await message.answer("Запускаю парсинг...")
    print(message.text)
    max_pages = int(message.text)
    json_document = FSInputFile(path='/Users/ruslansagritdinov/PycharmProjects/PythonProject/bot/game_name.json')
    await parser.run(max_pages=max_pages, parser=parser)
    await message.answer("Парсинг завершен")
    await message.answer_document(document=json_document)
    await state.clear()

@dp.callback_query(F.data == 'run_monitoring')
async def start_online_monitor(callback: CallbackQuery):
    await callback.message.answer("Мониторинг запускается...")
    await monitoring.monitor_online(interval=60, callback=callback)

@dp.callback_query(F.data == '')
async def get_last24h_history(callback: CallbackQuery): ...




async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
