import pytest
from pydantic import ValidationError
from app.schemas.task import TaskBase, TaskUpdate
from app.schemas.user import UserBase

# Requisito: "Cobrir casos normais, extremos e de erro"
# Requisito: "Uso de fixtures e parametrização"

@pytest.mark.parametrize(
    "title, description, should_pass",
    [
        ("Título Válido", "Desc", True),  # Caso Normal (Teste 1)
        ("Ok", "Desc", False),            # Caso de Erro (Teste 2 - curto)
        ("T" * 101, "Desc", False),       # Caso de Erro (Teste 3 - longo)
        ("Min", "Desc", True),            # Caso Extremo (Teste 4 - min)
        ("Max" * 20, "Desc", True),       # Caso Extremo (Teste 5 - max)
    ]
)
def test_task_base_title_validation(title, description, should_pass):
    """
    Testa a validação 'constr(min_length=3, max_length=100)' do título da tarefa.
    """
    if should_pass:
        task = TaskBase(title=title, description=description)
        assert task.title == title
    else:
        with pytest.raises(ValidationError):
            TaskBase(title=title, description=description)

# --- NOVOS TESTES ---

def test_user_schema_email_valido():
    """Teste 6: Caso Normal (Email válido)"""
    user = UserBase(username="teste", email="teste@dominio.com")
    assert user.email == "teste@dominio.com"

@pytest.mark.parametrize(
    "bad_email",
    [
        "teste.com",             # Teste 7 (sem @)
        "teste@.com",            # Teste 8 (sem dominio)
        "teste@dominio",         # Teste 9 (sem .com)
    ]
)
def test_user_schema_email_invalido(bad_email):
    """Testes de Erro (Emails inválidos)"""
    with pytest.raises(ValidationError):
        UserBase(username="teste", email=bad_email)

def test_task_update_schema_sucesso():
    """Teste 10: Caso Normal (Update válido)"""
    update_data = TaskUpdate(title="Novo Título", status="completed")
    assert update_data.title == "Novo Título"
    assert update_data.status == "completed"
    
def test_task_update_schema_titulo_curto():
    """Teste 11: Caso de Erro (Update com título curto)"""
    with pytest.raises(ValidationError):
        TaskUpdate(title="No") # Menos de 3 chars