from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.user import User # Fixture 'test_user'
from app.models.task import Task, TaskStatus # Para criar tarefas

# Fixtures usadas: 'client' e 'test_user' (definidas no conftest.py)

def test_create_user_success(client: TestClient):
    """Teste 1: Caso Normal: Cria um usuário pela API."""
    response = client.post(
        "/api/v1/users/",
        json={"username": "api_user", "email": "api@user.com"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "api_user"

def test_create_user_fail_duplicate_username(client: TestClient, test_user: User):
    """Teste 2: Caso de Erro: REGRA 4 (Duplicidade de Usuário)"""
    response = client.post(
        "/api/v1/users/",
        json={"username": "testuser", "email": "api2@user.com"}
    )
    assert response.status_code == 400
    assert "username já está em uso" in response.json()["detail"]

def test_create_task_api_fail_business_rule(client: TestClient, test_user: User):
    """Teste 3: Caso de Erro: API barra regra de negócio (data passada)."""
    response = client.post(
        "/api/v1/tasks/",
        json={
            "title": "API Task Atrasada",
            "owner_id": test_user.id,
            "due_date": "2020-01-01T12:00:00Z" # Data no passado
        }
    )
    assert response.status_code == 400
    assert "data de vencimento não pode estar no passado" in response.json()["detail"]

def test_delete_task_api_fail_business_rule(
    client: TestClient, db_session: Session, test_user: User
):
    """Teste 4: Caso de Erro: API barra regra de negócio (delete high priority)."""
    task = Task(title="API Task Importante", owner_id=test_user.id, priority="high")
    db_session.add(task); db_session.commit(); db_session.refresh(task)

    response = client.delete(f"/api/v1/tasks/{task.id}")
    
    assert response.status_code == 400
    assert "Não é permitido deletar tarefas de alta prioridade" in response.json()["detail"]

# --- NOVOS TESTES ---

def test_root_endpoint(client: TestClient):
    """Teste 5: Caso Normal (Verifica se a API está viva)"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Bem-vindo à API de Tarefas!"}

def test_get_user_success(client: TestClient, test_user: User):
    """Teste 6: Caso Normal (Busca usuário com sucesso)"""
    response = client.get(f"/api/v1/users/{test_user.id}")
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

def test_get_user_not_found(client: TestClient):
    """Teste 7: Caso de Erro (Usuário 404)"""
    response = client.get("/api/v1/users/999")
    assert response.status_code == 404
    assert "Usuário não encontrado" in response.json()["detail"]

def test_list_tasks_empty(client: TestClient):
    """Teste 8: Caso Normal (Lista tarefas vazia)"""
    response = client.get("/api/v1/tasks/")
    assert response.status_code == 200
    assert response.json() == []

def test_update_task_success(client: TestClient, db_session: Session, test_user: User):
    """Teste 10: Caso Normal (PATCH com sucesso)"""
    task = Task(title="Título Antigo", owner_id=test_user.id, status=TaskStatus.PENDING)
    db_session.add(task); db_session.commit(); db_session.refresh(task)
    
    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={"title": "Título Novo", "status": "completed"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Título Novo"
    assert data["status"] == "completed"

def test_update_task_not_found(client: TestClient):
    """Teste 11: Caso de Erro (PATCH 404)"""
    response = client.patch(
        "/api/v1/tasks/999",
        json={"title": "Inexistente"}
    )
    assert response.status_code == 404

def test_update_task_bad_data(client: TestClient, db_session: Session, test_user: User):
    """Teste 12: Caso de Erro (PATCH 422 - Validação)"""
    task = Task(title="T", owner_id=test_user.id);
    db_session.add(task); db_session.commit(); db_session.refresh(task)
    
    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={"title": "T"} # Título muito curto
    )
    assert response.status_code == 422 # Erro de validação do Pydantic

def test_export_csv_success(client: TestClient, db_session: Session, test_user: User):
    """Teste 13: Caso Normal (Exporta CSV)"""
    task = Task(title="Task CSV", owner_id=test_user.id);
    db_session.add(task); db_session.commit()
    
    response = client.get("/api/v1/tasks/export/csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "Task CSV" in response.text