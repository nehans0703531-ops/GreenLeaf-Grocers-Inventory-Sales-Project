import pytest
from app import app as flask_app
from database import init_db
@pytest.fixture
def client(tmp_path):
    path=tmp_path/"test.db"
    flask_app.config.update(TESTING=True,DATABASE=str(path),SECRET_KEY="test")
    init_db(str(path))
    with flask_app.test_client() as c:
        yield c
