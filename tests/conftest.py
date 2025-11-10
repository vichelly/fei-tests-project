import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import User # Importe seus modelos

# --- Configuração do Banco de Dados de Teste ---
# Usamos SQLite em memória para testes rápidos e isolados
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False} # Necessário para SQLite
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    """
    Fixture de sessão: Cria as tabelas no DB em memória uma vez por sessão de teste.
    'autouse=True' faz com que seja executada automaticamente.
    """
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """
    Fixture de função: Cria uma nova sessão (transação) para CADA teste.
    Isso garante que um teste não afete o outro (isolamento).
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session  # O teste é executado aqui

    session.close()
    transaction.rollback() # Desfaz tudo que o teste fez
    connection.close()


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """
    Fixture do TestClient da API.
    Ele usa a fixture 'db_session' para substituir a dependência 'get_db' da aplicação.
    """
    
    def override_get_db() -> Generator[Session, None, None]:
        """Substitui a dependência get_db real pela sessão de teste."""
        try:
            yield db_session
        finally:
            db_session.close() # Fechado pelo 'db_session' fixture

    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as c:
        yield c
        
    # Limpa a substituição depois
    del app.dependency_overrides[get_db]


# --- Fixtures de Dados (Requisito: "Uso de fixtures") ---

@pytest.fixture(scope="function")
def test_user(db_session: Session) -> User:
    """Fixture que cria um usuário padrão no DB de teste."""
    user = User(username="testuser", email="test@example.com")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user