from sqlalchemy import create_engine, Column, Integer, String, DateTime, select
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from database.models import Base, Game
import datetime


class RobloxGamesDB:
    def __init__(self, db_url: str = "sqlite:///games.db"):
        self.engine = create_engine(db_url, echo=False)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, expire_on_commit=False)

    def upsert_game(self, universeId: int, name: str, player_online: int):
        """
        Добавляет новую игру или обновляет существующую.
        """
        with self.Session() as session:
            now = datetime.datetime.now()
            game = Game(
                universeId=universeId,
                name=name,
                player_online=player_online,
                timestamp=now
            )
            session.merge(game)
            session.commit()

    def get_online(self, universeId: int) -> str | None:
        with self.Session() as session:
            game = session.get(Game, universeId)
            if game:
                return game.player_online
            return None

    def get_stats_last_24h(self, universeId: int):
        """Возвращает историю онлайна игры за последние 24 часа."""
        with self.Session() as session:
            since = datetime.datetime.now() - datetime.timedelta(hours=24)

            stmt = (
                select(Game)
                .where(Game.universeId == universeId, Game.timestamp >= since)
                .order_by(Game.timestamp.asc())
            )

            rows = session.execute(stmt).scalars().all()
            return rows