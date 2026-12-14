"""ذخیرهٔ بهر و شارژ شبیه‌سازی در SQLite."""

import json
from pathlib import Path

from sqlalchemy import Column, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "cmai.db"

Base = declarative_base()


class BatchRow(Base):
    __tablename__ = "batches"
    id = Column(String, primary_key=True)
    payload = Column(Text, nullable=False)


class ChargeRow(Base):
    __tablename__ = "charges"
    id = Column(String, primary_key=True)
    payload = Column(Text, nullable=False)


def _session():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}")
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def save(batches, charges):
    session = _session()
    try:
        session.add_all(BatchRow(id=row["id"], payload=json.dumps(row, ensure_ascii=False)) for row in batches)
        session.add_all(ChargeRow(id=row["id"], payload=json.dumps(row, ensure_ascii=False)) for row in charges)
        session.commit()
    finally:
        session.close()
