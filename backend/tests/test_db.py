from app import db


def test_set_and_get_cached_round_trip():
    db.init_db()
    db.set_cached("test-key", [{"a": 1}, {"a": 2}])

    result = db.get_cached("test-key", ttl_seconds=3600)

    assert result == [{"a": 1}, {"a": 2}]


def test_get_cached_returns_none_when_expired():
    db.init_db()
    db.set_cached("expiring-key", [{"a": 1}])

    # Negative TTL guarantees expiry regardless of clock resolution.
    result = db.get_cached("expiring-key", ttl_seconds=-1)

    assert result is None


def test_get_cached_returns_none_when_missing():
    db.init_db()
    assert db.get_cached("does-not-exist", ttl_seconds=3600) is None
