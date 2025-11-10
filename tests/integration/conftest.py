import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.db.base import Base
from app.db.session import get_db
from app.main import app


TEST_DATABASE_URL = "postgresql://postgres:1605@localhost:5432/todo_test_db"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session_integration() -> Generator[Session, None, None]:
    """
    Fixture de integração:
    1. Dropa todas as tabelas (para garantir um estado limpo).
    2. Cria todas as tabelas.
    3. Fornece uma sessão para o teste.
    4. Dropa todas as tabelas após o teste (limpeza).
    """
    # Limpa e cria as tabelas para CADA teste
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
    
    # Limpa no final
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session_integration: Session) -> Generator[TestClient, None, None]:
    """
    Fixture do TestClient que usa o banco de dados de TESTE REAL (PostgreSQL).
    Ele sobrescreve a dependência 'get_db' da aplicação.
    """
    
    def override_get_db_integration() -> Generator[Session, None, None]:
        """Substitui a dependência get_db pela sessão de teste real."""
        try:
            yield db_session_integration
        finally:
            db_session_integration.close()

    app.dependency_overrides[get_db] = override_get_db_integration
    
    with TestClient(app) as c:
        yield c
        
    # Limpa a substituição
    del app.dependency_overrides[get_db]