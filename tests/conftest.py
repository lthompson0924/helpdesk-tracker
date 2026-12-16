import pytest
from fastapi.testclient import TestClient

import app.db as db


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    from app.main import app
    with TestClient(app) as c: #runs startup, so tables get created
        yield c