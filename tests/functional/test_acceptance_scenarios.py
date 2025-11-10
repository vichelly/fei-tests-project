import pytest
from fastapi.testclient import TestClient

# Todos os testes usam as fixtures 'client' e 'test_user'
# do conftest.py desta pasta.

# --- Cenários Funcionais (Caixa-Preta) ---

def test_scenario_1_user_registration_success(client: TestClient):
    """
    ▶ CENÁRIO 1: Aceitação da criação de usuário.
    Foco: Testar a entrada (JSON) e a saída (201) da criação de usuário.
    """
    response = client.post(
        "/api/v1/users/",
        json={"username": "novo_usuario", "email": "novo@email.com"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "novo_usuario"
    assert data["email"] == "novo@email.com"

def test_scenario_2_user_registration_fail_duplicate_email(client: TestClient, test_user: dict):
    """
    ▶ CENÁRIO 2: Aceitação da regra de "email duplicado".
    Foco: Testar a regra de negócio de email único.
    """
    # 'test_user' fixture já criou "func@user.com"
    response = client.post(
        "/api/v1/users/",
        json={"username": "outro_usuario", "email": "func@user.com"}
    )
    assert response.status_code == 400
    assert "email já está em uso" in response.json()["detail"]

def test_scenario_3_task_creation_success(client: TestClient, test_user: dict):
    """
    ▶ CENÁRIO 3: Aceitação da criação de tarefa.
    Foco: Testar a entrada (JSON) e a saída (201) da criação de tarefa.
    """
    user_id = test_user["id"]
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa funcional 1", "owner_id": user_id}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Tarefa funcional 1"
    assert data["status"] == "pending" # Verifica o default

def test_scenario_4_task_creation_fail_past_due_date(client: TestClient, test_user: dict):
    """
    ▶ CENÁRIO 4: Aceitação da regra de "data de vencimento".
    Foco: Testar se a API bloqueia tarefas com data no passado.
    """
    user_id = test_user["id"]
    response = client.post(
        "/api/v1/tasks/",
        json={
            "title": "Tarefa Atrasada", 
            "owner_id": user_id,
            "due_date": "2010-01-01T00:00:00Z" # Data antiga
        }
    )
    assert response.status_code == 400
    assert "data de vencimento não pode estar no passado" in response.json()["detail"]

def test_scenario_5_task_modification_status(client: TestClient, test_user: dict):
    """
    ▶ CENÁRIO 5: Aceitação da modificação de tarefa.
    Foco: Testar se o usuário pode mudar o status de uma tarefa.
    """
    user_id = test_user["id"]
    # 1. Criar tarefa
    task_id = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa para completar", "owner_id": user_id}
    ).json()["id"]
    
    # 2. Atualizar status
    response = client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"status": "completed"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "completed"

def test_scenario_6_task_list_filtering(client: TestClient, test_user: dict):
    """
    ▶ CENÁRIO 6: Aceitação da filtragem de tarefas.
    Foco: Testar se a funcionalidade de filtro de lista funciona.
    """
    user_id = test_user["id"]
    # 1. Criar tarefas
    task_id = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa A (Pendente)", "owner_id": user_id}
    ).json()["id"]
    
    task_id_B = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa B (Completa)", "owner_id": user_id}
    ).json()["id"]
    client.patch(f"/api/v1/tasks/{task_id_B}", json={"status": "completed"})

    # 2. Filtrar por "completed"
    response = client.get("/api/v1/tasks/?status=completed")
    data = response.json()
    
    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["title"] == "Tarefa B (Completa)"

def test_scenario_7_task_delete_fail_high_priority(client: TestClient, test_user: dict):
    """
    ▶ CENÁRIO 7: Aceitação da regra de "deleção de prioridade alta".
    Foco: Testar se a API impede a deleção de tarefas 'high'.
    """
    user_id = test_user["id"]
    # 1. Criar tarefa 'high'
    task_id = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa MUITO importante", "owner_id": user_id, "priority": "high"}
    ).json()["id"]
    
    # 2. Tentar deletar
    response = client.delete(f"/api/v1/tasks/{task_id}")
    assert response.status_code == 400
    assert "Não é permitido deletar tarefas de alta prioridade" in response.json()["detail"]

def test_scenario_8_task_delete_success_low_priority(client: TestClient, test_user: dict):
    """
    ▶ CENÁRIO 8: Aceitação da deleção de tarefa (caminho feliz).
    Foco: Testar se uma tarefa normal ('low' priority) pode ser deletada.
    """
    user_id = test_user["id"]
    # 1. Criar tarefa 'low'
    task_id = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa normal", "owner_id": user_id, "priority": "low"}
    ).json()["id"]
    
    # 2. Deletar
    response = client.delete(f"/api/v1/tasks/{task_id}")
    assert response.status_code == 204