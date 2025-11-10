import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User

TEST_DATABASE_URL = "postgresql://postgres:1605@localhost:5432/todo_test_db"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session_functional() -> Generator[Session, None, None]:
    """
    Fixture funcional:
    Limpa e cria as tabelas para CADA cenário de teste, garantindo
    que um teste não interfira no outro.
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
    
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session_functional: Session) -> Generator[TestClient, None, None]:
    """
    Fixture do TestClient (Caixa-Preta) que usa o banco de dados de teste real.
    """
    
    def override_get_db_functional() -> Generator[Session, None, None]:
        yield db_session_functional

    app.dependency_overrides[get_db] = override_get_db_functional
    
    with TestClient(app) as c:
        yield c
        
    del app.dependency_overrides[get_db]

# --- Fixture Auxiliar ---
@pytest.fixture(scope="function")
def test_user(client: TestClient) -> dict:
    """
    Fixture funcional que cria um usuário padrão pela API
    e retorna seus dados em dict.
    """
    response = client.post(
        "/api/v1/users/", 
        json={"username": "func_user", "email": "func@user.com"}
    )
    assert response.status_code == 201
    return response.json()