"""ذخیرهٔ پاس‌های جوش در SQLite تا مسیر داده از شبیه‌ساز تا رابط جدا باشد."""

from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import Boolean, Column, Float, Integer, String, Text, create_engine, select
from sqlalchemy.orm import declarative_base, sessionmaker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DB_PATH = DATA / "wdqp.db"

Base = declarative_base()


class PassRow(Base):
    __tablename__ = "passes"

    pass_id = Column(String, primary_key=True)
    seam_id = Column(String, index=True)
    campaign = Column(Integer, index=True)
    is_test = Column(Boolean, index=True)
    equipment_tag = Column(String, index=True)
    equipment_title = Column(String)
    service = Column(String)
    design_pressure = Column(Float)
    lethal = Column(Boolean)
    joint_category = Column(String)
    process = Column(String)
    material = Column(String)
    joint = Column(String)
    position = Column(String)
    thickness = Column(Float)
    current = Column(Float)
    voltage = Column(Float)
    speed = Column(Float)
    heat_input = Column(Float)
    preheat = Column(Float)
    interpass = Column(Float)
    ambient = Column(Float)
    humidity = Column(Float)
    wind = Column(Float)
    low_hydrogen = Column(Boolean)
    pwht = Column(Boolean)
    welder_id = Column(String, index=True)
    welder_skill = Column(Float)
    prior_defect_rate = Column(Float)
    in_wps = Column(Boolean)
    defect = Column(Boolean)
    defect_type = Column(String)
    carbon_eq = Column(Float)
    p_defect = Column(Float)
    band = Column(String)
    probs_json = Column(Text)


_BOOL = {"lethal", "low_hydrogen", "pwht", "in_wps", "defect", "is_test"}
_SKIP = {"probs"}


def _engine():
    DATA.mkdir(parents=True, exist_ok=True)
    return create_engine(f"sqlite:///{DB_PATH.as_posix()}", future=True)


def save_records(records: list[dict]) -> None:
    engine = _engine()
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, future=True)
    with Session() as session:
        for row in records:
            payload = {c.name: row.get(c.name) for c in PassRow.__table__.columns if c.name != "probs_json"}
            payload["probs_json"] = json.dumps(row.get("probs", {}), ensure_ascii=False)
            session.add(PassRow(**payload))
        session.commit()


def load_records() -> list[dict]:
    engine = _engine()
    Session = sessionmaker(bind=engine, future=True)
    with Session() as session:
        rows = session.scalars(select(PassRow).order_by(PassRow.campaign, PassRow.pass_id)).all()
        out = []
        for row in rows:
            item = {c.name: getattr(row, c.name) for c in PassRow.__table__.columns if c.name != "probs_json"}
            item["probs"] = json.loads(row.probs_json or "{}")
            out.append(item)
        return out
