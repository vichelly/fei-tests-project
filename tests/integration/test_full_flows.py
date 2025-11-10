import pytest
from fastapi.testclient import TestClient

# Todos os testes aqui usam a fixture 'client' do 'conftest.py' desta pasta,
# que usa o banco de dados PostgreSQL de teste.

def test_user_and_task_full_crud_flow(client: TestClient):
    """
    TESTE DE FLUXO 1: Testa o CRUD completo de usuário e tarefa.
    Cria usuário -> Cria tarefa -> Atualiza tarefa -> Lê tarefa -> Deleta tarefa.
    """
    # 1. Criar Usuário
    user_response = client.post(
        "/api/v1/users/", 
        json={"username": "flow_user", "email": "flow@user.com"}
    )
    assert user_response.status_code == 201
    user_id = user_response.json()["id"]

    # 2. Criar Tarefa
    task_response = client.post(
        "/api/v1/tasks/",
        json={"title": "Minha Tarefa de Fluxo", "owner_id": user_id}
    )
    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    # 3. Atualizar Tarefa
    patch_response = client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"title": "Título Atualizado", "status": "completed"}
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["title"] == "Título Atualizado"
    assert patch_response.json()["status"] == "completed"

    # 4. Deletar Tarefa
    delete_response = client.delete(f"/api/v1/tasks/{task_id}")
    assert delete_response.status_code == 204

    # 5. Verificar se foi deletada
    get_response = client.get(f"/api/v1/tasks/{task_id}")
    assert get_response.status_code == 404 # Esperado, pois não existe mais

def test_duplicate_user_flow(client: TestClient):
    """
    TESTE DE FLUXO 2: Testa a regra de negócio de duplicidade de usuário.
    Cria usuário -> Tenta criar o MESMO usuário de novo.
    """
    # 1. Criar Usuário
    client.post(
        "/api/v1/users/",
        json={"username": "user_duplicado", "email": "duplicado@user.com"}
    )
    
    # 2. Tentar criar de novo
    response = client.post(
        "/api/v1/users/",
        json={"username": "user_duplicado", "email": "outro@email.com"}
    )
    assert response.status_code == 400
    assert "username já está em uso" in response.json()["detail"]

def test_task_limit_flow(client: TestClient):
    """
    TESTE DE FLUXO 3: Testa a regra de negócio de limite de 10 tarefas.
    Cria usuário -> Cria 10 tarefas -> Tenta criar a 11ª.
    """
    # 1. Criar Usuário
    user_id = client.post(
        "/api/v1/users/", 
        json={"username": "user_limitado", "email": "limitado@user.com"}
    ).json()["id"]

    # 2. Criar 10 tarefas
    for i in range(10):
        response = client.post(
            "/api/v1/tasks/",
            json={"title": f"Tarefa {i}", "owner_id": user_id}
        )
        assert response.status_code == 201

    # 3. Tentar criar a 11ª
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa 11", "owner_id": user_id}
    )
    assert response.status_code == 400
    assert "limite de 10 tarefas pendentes" in response.json()["detail"]

def test_high_priority_delete_flow(client: TestClient):
    """
    TESTE DE FLUXO 4: Testa a regra de negócio de deleção de prioridade alta.
    Cria tarefa "high" -> Tenta deletar (falha) -> Muda para "low" -> Deleta (sucesso).
    """
    # 1. Criar Usuário e Tarefa
    user_id = client.post("/api/v1/users/", json={"username": "user_hipri", "email": "hipri@user.com"}).json()["id"]
    task_id = client.post(
        "/api/v1/tasks/",
        json={"title": "Importante", "owner_id": user_id, "priority": "high"}
    ).json()["id"]

    # 2. Tentar deletar (deve falhar)
    response_fail = client.delete(f"/api/v1/tasks/{task_id}")
    assert response_fail.status_code == 400
    assert "Não é permitido deletar tarefas de alta prioridade" in response_fail.json()["detail"]
    
    # 3. Mudar prioridade
    client.patch(f"/api/v1/tasks/{task_id}", json={"priority": "low"})

    # 4. Tentar deletar de novo (deve funcionar)
    response_success = client.delete(f"/api/v1/tasks/{task_id}")
    assert response_success.status_code == 204

def test_filtering_and_sorting_flow(client: TestClient):
    """
    TESTE DE FLUXO 5: Testa a listagem com filtros e ordenação.
    Cria 3 tarefas -> ATUALIZA 1 -> Lista filtrando -> Lista ordenando.
    """
    # 1. Criar Usuário e Tarefas (todas serão 'pending' por padrão)
    user_id = client.post("/api/v1/users/", json={"username": "user_filter", "email": "filter@user.com"}).json()["id"]
    task_a_id = client.post("/api/v1/tasks/", json={"title": "Task A", "owner_id": user_id, "priority": "high"}).json()["id"]
    task_b_id = client.post("/api/v1/tasks/", json={"title": "Task B", "owner_id": user_id, "priority": "low"}).json()["id"]
    task_c_id = client.post("/api/v1/tasks/", json={"title": "Task C", "owner_id": user_id, "priority": "medium"}).json()["id"]
    
    # 2. ATUALIZAR Task B para "completed"
    client.patch(f"/api/v1/tasks/{task_b_id}", json={"status": "completed"})

    # 3. Testar Filtro (status=pending) - Agora deve retornar 2
    response = client.get("/api/v1/tasks/?status=pending")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2  # <--- Corrigido
    # Verifica se os títulos corretos foram retornados
    titles = {task["title"] for task in data}
    assert titles == {"Task A", "Task C"}

    # 4. Testar Ordenação (priority)
    response = client.get("/api/v1/tasks/?sort_by=priority")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["title"] == "Task A" # High
    assert data[1]["title"] == "Task C" # Medium
    assert data[2]["title"] == "Task B" # Low

def test_csv_export_flow(client: TestClient):
    """
    TESTE DE FLUXO 6: Testa a funcionalidade de exportação de CSV.
    Cria 2 tarefas -> Exporta -> Verifica o conteúdo do CSV.
    """
    # 1. Criar Usuário e Tarefas
    user_id = client.post("/api/v1/users/", json={"username": "user_csv", "email": "csv@user.com"}).json()["id"]
    client.post("/api/v1/tasks/", json={"title": "Primeira Tarefa CSV", "owner_id": user_id})
    client.post("/api/v1/tasks/", json={"title": "Segunda Tarefa CSV", "owner_id": user_id})

    # 2. Chamar exportação
    response = client.get("/api/v1/tasks/export/csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    
    # 3. Verificar conteúdo
    csv_content = response.text
    assert "id,title,status,priority,due_date,owner_id" in csv_content
    assert "Primeira Tarefa CSV" in csv_content
    assert "Segunda Tarefa CSV" in csv_content

def test_get_non_existent_user_flow(client: TestClient):
    """TESTE 7: Testa 404 ao buscar usuário que não existe."""
    response = client.get("/api/v1/users/999")
    assert response.status_code == 404

def test_delete_non_existent_task_flow(client: TestClient):
    """TESTE 8: Testa 404 ao deletar tarefa que não existe."""
    response = client.delete("/api/v1/tasks/999")
    assert response.status_code == 404
    assert "Tarefa não encontrada" in response.json()["detail"]

def test_update_non_existent_task_flow(client: TestClient):
    """TESTE 9: Testa 404 ao atualizar tarefa que não existe."""
    response = client.patch("/api/v1/tasks/999", json={"title": "Novo"})
    assert response.status_code == 404
    assert "Tarefa não encontrada" in response.json()["detail"]
    
def test_create_task_with_non_existent_owner_flow(client: TestClient):
    """TESTE 10: Testa 404 ao criar tarefa para um usuário que não existe."""
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa Órfã", "owner_id": 999}
    )
    assert response.status_code == 404
    assert "Usuário (owner) não encontrado" in response.json()["detail"]