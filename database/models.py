from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime

Base = declarative_base()


class Game(Base):
    __tablename__ = "games"

    universeId = Column(Integer, primary_key=True, autoincrement=False)
    name = Column(String, nullable=False)
    player_online = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)


    def __repr__(self):
        return f"<Game(universeId={self.universeId}, name='{self.name}', online={self.player_online})>"
