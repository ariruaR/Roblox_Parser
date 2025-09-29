import json
import re
import time

import requests
import uuid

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

    def get_games_by_keyword(self, keyword: str, count: int = 20, start_index: int = 0):
        """
        Основной метод:
        1. Ищет игры по ключевому слову (в т.ч. кириллицей).
        2. Извлекает universeId.
        3. Возвращает подробные параметры игр (название, описание, жанр и т.д.).
        """
        search_data = self.search_games(keyword, count, start_index)


        # details = self.get_games_details(universe_ids)
        return search_data['searchResults']

    def save_json(self, data: str):
        try:
            with open("data.json", "w", encoding="utf-8") as file:
                file.write(json.dumps(data, indent=2, ensure_ascii=False))
            return True
        except Exception as e:
            print(f"Ошибка сохранения в файл: {e}")
            return False

if __name__ == "__main__":
    parser = RobloxGamesParser()

    russian_game = []
    cyrillic_re = re.compile(r"[\u0400-\u04FF\u0500-\u052F\u2DE0-\u2DFF\uA640-\uA69F]")
    # Пример: ищем игры со словом "школа"
    max_pages = 10
    for page in range(max_pages):
        a = ord('а')
        for letter in [chr(i) for i in range(a, a + 32)]:
            start_index = page * 20
            print(start_index)
            games = parser.get_games_by_keyword(letter, count=20, start_index=start_index)
            # print(games)

            for g in games:
                # print(g)
                g_content = g['contents']
                for g in g_content:
                    print(g)
                    if cyrillic_re.search(g['name']) or cyrillic_re.search(g['description']):
                        result_data = {
                            "Name": g['name'],
                            "Player online": g['playerCount'],
                        }
                        russian_game.append(result_data)
        time.sleep(1.0)
    parser.save_json(russian_game)
