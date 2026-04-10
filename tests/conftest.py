import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import repository as repo
from main import app
from fastapi.testclient import TestClient

client = TestClient(app)

PLAYER_A = {"name": "Wayne Gretzky", "age": 30, "height": 6.0, "weight": 185.0, "number": 99}
PLAYER_B = {"name": "Mario Lemieux", "age": 28, "height": 6.4, "weight": 230.0, "number": 66}


@pytest.fixture(autouse=True)
def _fresh_db(tmp_path):
    """Use a temporary SQLite DB for every test."""
    db_file = str(tmp_path / "test.db")
    repo.DB_PATH = db_file
    repo.init_db()
    yield
