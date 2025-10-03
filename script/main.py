import datetime
import json
import re
import time
import requests
import uuid
import asyncio
from script.modules.roblox import RobloxGamesMonitor

class RobloxGamesParser:
    def __init__(self, user_agent: str = "MyParser/1.0"):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept": "application/json, text/html, */*"
        })

    def search_games(self, keyword: str, count: int = 20, start_index: int = 0):
        """
        Поиск игр по ключевому слову через search-api.
        Возвращает список raw-результатов (в т.ч. пользователи, группы, игры).
        """
        session_id = str(uuid.uuid4())
        url = "https://apis.roblox.com/search-api/omni-search"
        params = {
            "searchQuery": keyword,
            "sessionId": session_id,
            "count": count,
            "startIndex": start_index,
        }
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        return resp.json()

    def get_games_details(self, universe_ids):
        """
        Получение подробных данных об играх по universeIds.
        """
        if not universe_ids:
            return []

        url = "https://games.roblox.com/v1/games"
        params = {"universeIds": ",".join(map(str, universe_ids))}
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        return resp.json()

    async def get_games_by_keyword(self, keyword: str, count: int = 20, start_index: int = 0):
        search_data = self.search_games(keyword, count, start_index)
        return search_data['searchResults']

    def save_json(self, data: str, file_name: str):
        try:
            with open(f"{file_name}.json", "a", encoding="utf-8") as file:
                    file.write(json.dumps([d for d in data], indent=2, ensure_ascii=False))
            return True
        except Exception as e:
            print(f"Ошибка сохранения в файл: {e}")
            return False
    @staticmethod
    async def run(max_pages: int, parser):
        cyrillic_re = re.compile(r"[\u0400-\u04FF\u0500-\u052F\u2DE0-\u2DFF\uA640-\uA69F]")
        russian_game = []
        try:
            for page in range(max_pages):
                a = ord('а')
                for letter in [chr(i) for i in range(a, a + 32)]:
                    start_index = page * 20
                    print(start_index)
                    games = await parser.get_games_by_keyword(letter, count=20, start_index=start_index)
                    # print(games)
                    for g in games:
                        # print(g)
                        g_content = g['contents']
                        for g in g_content:
                            print(g)
                            if cyrillic_re.search(g['name']) or cyrillic_re.search(g['description']):
                                result_data = {
                                    "universeId": g['universeId'],
                                    "Name": g['name'],
                                }
                                russian_game.append(result_data)
                time.sleep(1.0)
                parser.save_json(russian_game, "game_name")
        except Exception as e:
            parser.save_json(russian_game, "game_name")
            print(e)





async def main():
    parser = RobloxGamesParser()
    monitor = RobloxGamesMonitor('game_name.json')



    max_pages = 1
    while True:
        try:
            command = input(
                "Введите команду: \n[1] - Запустить парсер игр\n[2] - Запустить мониторинг онлайна\n[3] - Выйти из программы\n[4] - Получить онлайн за 24ч\n> ")
            if command == "1":
                max_pages = int(input("Введите кол-во страниц для парсинга, по умолчанию: 1, игр на странице: 20\n> "))
                await parser.run(max_pages=max_pages, parser=parser)
            if command == "2":
                monitor.monitor_online(interval=60)
            if command == "3":
                print("Завершаюсь..")
                break
            if command == "4":
                universeId = int(input("Введите айди игры которой хотите посмотреть онлайн: "))
                rows = monitor.db.get_stats_last_24h(universeId)
                print(rows)
        except KeyboardInterrupt:
            print("Завершаюсь..")

if __name__ == "__main__":
    asyncio.run(main())


