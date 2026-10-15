
from app.core.db import get_db


def test_usa_banco_exclusivo_de_testes():
    assert get_db().name == "quindim_test"
