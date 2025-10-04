import json
import time
import requests
from pathlib import Path

from aiogram.types import CallbackQuery

from script.database.db import RobloxGamesDB


def check_anomaly(d_online: int, N: int, o: int, half_online: int):
    is_anomaly = d_online > (half_online + N * o)
    return is_anomaly


class RobloxGamesMonitor:
    def __init__(self, json_file: str = 'game_name.json', user_agent: str = "RobloxMonitor/1.0"):
        self.json_file = Path(json_file)
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept": "application/json"
        })
        self.db = RobloxGamesDB()

    def load_games(self):
        """Загружает список игр из JSON (только universeId и Name)."""
        if not self.json_file.exists():
            return []
        with open(self.json_file, "r", encoding="utf-8") as f:
            return json.load(f)

    async def get_online(self, universe_ids):
        """Запрашивает текущий онлайн по списку universeIds."""
        if not universe_ids:
            return {}

        url = "https://games.roblox.com/v1/games"
        data = []
        for univ_id in universe_ids:
            params = {"universeIds": univ_id}
            resp = self.session.get(url, params=params)
            resp.raise_for_status()

            data_1 = resp.json().get("data")
            data.append(data_1)
            print(f"Запрос на url: {resp.url}\nСтатус запроса: {resp.status_code}")
            time.sleep(1)
        return data

    async def monitor_online(self, interval: int = 60, callback: CallbackQuery = None):
        """Каждые interval секунд выводит в консоль онлайн игроков."""
        await callback.message.answer(f"[INFO] Мониторинг каждые {interval} сек.")
        while True:
            games = self.load_games()
            if not games:
                await callback.message.answer("[WARN] Файл пустой.")
                time.sleep(interval)
                break

            universe_ids = [g["universeId"] for g in games]
            online_data = await self.get_online(universe_ids)

            await callback.message.answer(f"\n[INFO] {time.strftime('%Y-%m-%d %H:%M:%S')}")
            for data in online_data:
                for d in data:
                    self.db.upsert_game(universeId=int(d['id']), name=d['name'], player_online=int(d['playing']))
                    print(f"Успешное добавление игры с ID: {d['id']}")
                    d_online = self.db.get_online(d['id']) - d['playing']
                    if check_anomaly(d_online, 2, 1, d['playing']):
                        await callback.message.answer(f"АНОМАЛИЯ! Отклонение на {d_online} в игре {d['name']} ID: {d['id']}")
                        time.sleep(1)
            time.sleep(interval)

if __name__ == "__main__":
    monitor = RobloxGamesMonitor("games.json")
    monitor.monitor_online(interval=60)
