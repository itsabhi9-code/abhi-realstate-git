"""Lightweight cache for RentCast responses, keyed by query parameters.

Uses SQLAlchemy Core (not the ORM) so the same code works against SQLite in
development and PostgreSQL later by just changing `DATABASE_URL` -- no
query changes needed.
"""

import json
import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import Column, DateTime, MetaData, String, Table, Text, create_engine, delete, insert, select

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./comps.db")


def _utcnow() -> datetime:
    """Naive UTC timestamp -- kept tz-naive so it round-trips consistently
    through both SQLite and PostgreSQL DateTime columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)
metadata = MetaData()

sale_cache = Table(
    "sale_cache",
    metadata,
    Column("cache_key", String, primary_key=True),
    Column("payload", Text, nullable=False),
    Column("fetched_at", DateTime, nullable=False),
)


def init_db() -> None:
    metadata.create_all(engine)


def get_cached(cache_key: str, ttl_seconds: int) -> Optional[list]:
    with engine.connect() as conn:
        row = conn.execute(
            select(sale_cache).where(sale_cache.c.cache_key == cache_key)
        ).fetchone()
    if row is None:
        return None
    if _utcnow() - row.fetched_at > timedelta(seconds=ttl_seconds):
        return None
    return json.loads(row.payload)


def set_cached(cache_key: str, data: list) -> None:
    payload = json.dumps(data)
    with engine.begin() as conn:
        conn.execute(delete(sale_cache).where(sale_cache.c.cache_key == cache_key))
        conn.execute(
            insert(sale_cache).values(
                cache_key=cache_key, payload=payload, fetched_at=_utcnow()
            )
        )
