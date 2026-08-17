import os

# Point the DB cache at a dedicated test file before anything imports app.db,
# so tests never touch the dev comps.db.
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_comps.db")

import pytest


@pytest.fixture(autouse=True)
def no_rentcast_key(monkeypatch):
    """Force the mock-data path regardless of the host environment."""
    monkeypatch.delenv("RENTCAST_API_KEY", raising=False)
    monkeypatch.delenv("RENTCAST_ENABLED", raising=False)
