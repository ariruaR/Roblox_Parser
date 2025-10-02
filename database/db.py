from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from database.models import Base, Game
import datetime


class RobloxGamesDB:
    def __init__(self, db_url: str = "sqlite:///games.db"):
        self.engine = create_engine(db_url, echo=False, expire_on_commit=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def upsert_game(self, universeId: int, name: str, player_online: int):
        """
        Добавляет новую игру или обновляет существующую.
        """
        session = self.Session()
        game = session.get(Game, universeId)

        now = datetime.datetime.now()
        if game:
            game.name = name
            game.player_online = player_online
            game.updated_at = now
        else:
            game = Game(
                universeId=universeId,
                name=name,
                player_online=player_online,
                updated_at=now
            )
            session.add(game)

        session.commit()
        session.close()
    def get_online(self, universeId: int) -> str | None:
        with self.Session as session:
            game = session.get(Game, universeId)
            if game:
                return game.player_online
            return None