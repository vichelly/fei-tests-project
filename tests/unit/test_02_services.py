import pytest
from datetime import datetime, timedelta, timezone

from app.services.task_service import TaskService
from app.schemas.task import TaskCreate
from app.models.user import User
from app.models.task import Task, TaskStatus, TaskPriority
from app.utils.exceptions import TaskLogicError, NotFoundError
from sqlalchemy.orm import Session

# Requisito: "Testar todas as funções e métodos isoladamente"

# --- Testes de create_task e delete_task (6 testes) ---

def test_create_task_success(db_session: Session, test_user: User):
    """Teste 1: Caso Normal: Cria uma tarefa com sucesso."""
    service = TaskService()
    task_in = TaskCreate(
        title="Minha Tarefa", 
        owner_id=test_user.id,
        due_date=datetime.now(timezone.utc) + timedelta(days=1)
    )
    task = service.create_task(db=db_session, task_in=task_in)
    assert task.id is not None
    assert task.title == "Minha Tarefa"
    
def test_create_task_fail_due_date_in_past(db_session: Session, test_user: User):
    """Teste 2: Caso de Erro: REGRA 2 (Data Passada)"""
    service = TaskService()
    task_in = TaskCreate(
        title="Tarefa Atrasada", 
        owner_id=test_user.id,
        due_date=datetime.now(timezone.utc) - timedelta(days=1)
    )
    with pytest.raises(TaskLogicError) as exc_info:
        service.create_task(db=db_session, task_in=task_in)
    assert "data de vencimento não pode estar no passado" in str(exc_info.value)

def test_create_task_fail_owner_not_found(db_session: Session):
    """Teste 3: Caso de Erro: Usuário (owner_id) não existe."""
    service = TaskService()
    task_in = TaskCreate(title="Tarefa Órfã", owner_id=999) # ID 999 não existe
    with pytest.raises(NotFoundError) as exc_info:
        service.create_task(db=db_session, task_in=task_in)
    assert "Usuário (owner) não encontrado" in str(exc_info.value)

def test_create_task_fail_limit_reached(db_session: Session, test_user: User):
    """Teste 4: Caso Extremo/Erro: REGRA 1 (Limite de 10 tarefas)"""
    service = TaskService()
    for i in range(10):
        db_session.add(Task(title=f"Tarefa {i}", owner_id=test_user.id, status=TaskStatus.PENDING))
    db_session.commit()
    
    task_in = TaskCreate(title="A 11a Tarefa", owner_id=test_user.id)
    with pytest.raises(TaskLogicError) as exc_info:
        service.create_task(db=db_session, task_in=task_in)
    assert "limite de 10 tarefas pendentes" in str(exc_info.value)

def test_delete_task_fail_high_priority(db_session: Session, test_user: User):
    """Teste 5: Caso de Erro: REGRA 3 (Proibição de Delete)"""
    service = TaskService()
    task = Task(title="Muito Importante", owner_id=test_user.id, priority=TaskPriority.HIGH)
    db_session.add(task); db_session.commit(); db_session.refresh(task)
    
    with pytest.raises(TaskLogicError) as exc_info:
        service.delete_task(db=db_session, task_id=task.id)
    assert "Não é permitido deletar tarefas de alta prioridade" in str(exc_info.value)

def test_delete_task_success(db_session: Session, test_user: User):
    """Teste 6: Caso Normal: Deleta uma tarefa de prioridade baixa com sucesso."""
    service = TaskService()
    task = Task(title="Pode deletar", owner_id=test_user.id, priority=TaskPriority.LOW)
    db_session.add(task); db_session.commit(); db_session.refresh(task)
    task_id = task.id
    
    service.delete_task(db=db_session, task_id=task_id)
    
    deleted_task = db_session.get(Task, task_id)
    assert deleted_task is None

# --- NOVOS TESTES ---
# Testes para get_tasks_with_filters (8 testes)

@pytest.fixture(scope="function")
def setup_tasks_for_filtering(db_session: Session, test_user: User):
    """Fixture auxiliar para criar um conjunto de tarefas para testar filtros."""
    task1 = Task(title="T1", owner_id=test_user.id, status=TaskStatus.PENDING, priority=TaskPriority.HIGH, due_date=datetime.now(timezone.utc) + timedelta(days=2))
    task2 = Task(title="T2", owner_id=test_user.id, status=TaskStatus.COMPLETED, priority=TaskPriority.LOW, due_date=datetime.now(timezone.utc) + timedelta(days=1))
    task3 = Task(title="T3", owner_id=test_user.id, status=TaskStatus.PENDING, priority=TaskPriority.MEDIUM, due_date=datetime.now(timezone.utc) + timedelta(days=3))
    db_session.add_all([task1, task2, task3])
    db_session.commit()
    return [task1, task2, task3]

def test_get_tasks_no_filters(db_session: Session, setup_tasks_for_filtering):
    """Teste 7: Caso Normal (Get all)"""
    service = TaskService()
    tasks = service.get_tasks_with_filters(db_session, None, None, None)
    assert len(tasks) == 3

def test_get_tasks_filter_by_status(db_session: Session, setup_tasks_for_filtering):
    """Teste 8: Caso Normal (Filtro por status)"""
    service = TaskService()
    tasks = service.get_tasks_with_filters(db_session, TaskStatus.PENDING, None, None)
    assert len(tasks) == 2
    assert tasks[0].title == "T1"
    assert tasks[1].title == "T3"

def test_get_tasks_filter_by_priority(db_session: Session, setup_tasks_for_filtering):
    """Teste 9: Caso Normal (Filtro por prioridade)"""
    service = TaskService()
    tasks = service.get_tasks_with_filters(db_session, None, TaskPriority.HIGH, None)
    assert len(tasks) == 1
    assert tasks[0].title == "T1"

def test_get_tasks_filter_by_status_and_priority(db_session: Session, setup_tasks_for_filtering):
    """Teste 10: Caso Normal (Filtro combinado)"""
    service = TaskService()
    tasks = service.get_tasks_with_filters(db_session, TaskStatus.PENDING, TaskPriority.MEDIUM, None)
    assert len(tasks) == 1
    assert tasks[0].title == "T3"

def test_get_tasks_filter_no_results(db_session: Session, setup_tasks_for_filtering):
    """Teste 11: Caso Extremo (Filtro sem resultados)"""
    service = TaskService()
    tasks = service.get_tasks_with_filters(db_session, TaskStatus.IN_PROGRESS, None, None)
    assert len(tasks) == 0

def test_get_tasks_sort_by_due_date_asc(db_session: Session, setup_tasks_for_filtering):
    """Teste 12: Caso Normal (Ordenação)"""
    service = TaskService()
    tasks = service.get_tasks_with_filters(db_session, None, None, "due_date_asc")
    assert len(tasks) == 3