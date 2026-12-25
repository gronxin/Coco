import sqlite3
import pytest


def test_connections_close_after_commit_and_rollback(fixture_store):
    store, _ = fixture_store
    retained = []
    for index in range(300):
        with store.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO config VALUES ('connection-test', ?)", (str(index),))
            retained.append(connection)
    for connection in retained:
        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            connection.execute("SELECT 1")
    with pytest.raises(RuntimeError):
        with store.connect() as failed:
            failed.execute("UPDATE config SET value='rollback' WHERE key='connection-test'")
            raise RuntimeError("abort")
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        failed.execute("SELECT 1")
    with store.connect() as connection:
        assert connection.execute("SELECT value FROM config WHERE key='connection-test'").fetchone()[0] == '299'
