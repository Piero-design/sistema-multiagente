import os
import pytest

@pytest.fixture
def postgres_test():
    if os.getenv("G6_TEST_DB") != "1":
        pytest.skip("Usar G6_TEST_DB=1 con una base PostgreSQL de pruebas cargada con la semilla G6")
