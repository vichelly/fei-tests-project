import pytest
from fastapi.testclient import TestClient
from app.models.task import Task, TaskStatus, TaskPriority
from app.utils.exceptions import TaskLogicError, NotFoundError
from datetime import datetime

# A fixture 'client' vem do conftest.py da pasta tests/ (usa o DB SQLite)
# A fixture 'mocker' vem do plugin pytest-mock

def test_create_task_mock_service_success(client: TestClient, mocker):
    """
    ▶ CENÁRIO 1: Simular resposta de sucesso do serviço.
    Testa se o endpoint retorna 201 quando o serviço funciona.
    """
    # 1. Preparar o Mock (o "dublê")
    
    # Criamos uma "Task" falsa que o serviço fingirá retornar
    fake_task = Task(
        id=100,
        title="Tarefa Mockada",
        owner_id=1,
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        created_at=datetime.utcnow()
    )
    
    # "Patcheamos" (interceptamos) a chamada ao método real
    mock_create = mocker.patch(
        "app.services.task_service.TaskService.create_task",
        return_value=fake_task # Dizemos a ele o que retornar
    )
    
    # 2. Executar o Teste (Caixa-Branca na API)
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa Mockada", "owner_id": 1}
    )
    
    # 3. Validar
    assert response.status_code == 201
    assert response.json()["title"] == "Tarefa Mockada"
    assert response.json()["id"] == 100
    mock_create.assert_called_once() # Garante que o método foi chamado

def test_create_task_mock_service_business_error(client: TestClient, mocker):
    """
    ▶ CENÁRIO 2: Simular uma exceção de regra de negócio.
    Testa se o endpoint trata corretamente o TaskLogicError do serviço.
    """
    # 1. Preparar o Mock
    # Dizemos ao "dublê" para lançar um erro quando for chamado
    mock_create = mocker.patch(
        "app.services.task_service.TaskService.create_task",
        side_effect=TaskLogicError(detail="Erro de negócio simulado")
    )

    # 2. Executar
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa que falha", "owner_id": 1}
    )
    
    # 3. Validar
    # O endpoint deve "pegar" a exceção e retornar um 400
    assert response.status_code == 400
    assert "Erro de negócio simulado" in response.json()["detail"]
    mock_create.assert_called_once()

def test_create_task_mock_service_not_found(client: TestClient, mocker):
    """
    ▶ CENÁRIO 3: Simular uma exceção de "Não Encontrado".
    Testa se o endpoint trata corretamente o NotFoundError (ex: usuário não existe).
    """
    # 1. Preparar o Mock
    mock_create = mocker.patch(
        "app.services.task_service.TaskService.create_task",
        side_effect=NotFoundError(detail="Usuário 999 não existe")
    )

    # 2. Executar
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Tarefa órfã", "owner_id": 999}
    )
    
    # 3. Validar
    # O endpoint deve "pegar" a exceção e retornar um 404
    assert response.status_code == 404
    assert "Usuário 999 não existe" in response.json()["detail"]