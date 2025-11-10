import logging
import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.task_service import TaskService
from app.models.task import TaskStatus, TaskPriority
from app.schemas import task as task_schema
from app.schemas import user as user_schema
from app.models.user import User # Para CRUD de usuário
from app.models.task import Task # Para CRUD de usuário
from app.utils.exceptions import TaskLogicError, NotFoundError
from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, HTTPException, Query # ... (resto dos imports)

# Setup
router = APIRouter()
logger = logging.getLogger(__name__)

# Injeção de Dependência do Serviço
def get_task_service() -> TaskService:
    return TaskService()

# --- 5 OPERAÇÕES CRUD ---

# CRUD 1: Create (User)
@router.post("/users/", response_model=user_schema.UserInDB, status_code=201)
def create_user(user_in: user_schema.UserCreate, db: Session = Depends(get_db)):
    """Cria um novo usuário. (Docstring para documentação)"""
    logger.info(f"Criando usuário: {user_in.username}")
    
    db_user = User(**user_in.model_dump())
    
    # (Dentro da função create_user)
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError as e:
        db.rollback() 
        logger.warning(f"Erro de integridade ao criar usuário: {e}")
        
        error_message = str(e).lower()

        # Check para SQLite E PostgreSQL (ix_users_username é o nome do índice)
        if "ix_users_username" in error_message or "unique constraint failed: users.username" in error_message:
            raise HTTPException(status_code=400, detail="Este username já está em uso.")
        
        # Check para SQLite E PostgreSQL (ix_users_email é o nome do índice)
        if "ix_users_email" in error_message or "unique constraint failed: users.email" in error_message:
            raise HTTPException(status_code=400, detail="Este email já está em uso.")
        
        # Caso genérico
        raise HTTPException(status_code=400, detail="Erro de integridade no banco de dados. Verifique os campos únicos.")

        
# CRUD 2: Read (User)
@router.get("/users/{user_id}", response_model=user_schema.UserInDB)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Busca um usuário pelo ID. (Docstring para documentação)"""
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return db_user

# CRUD 3: Create (Task) - Usa o Serviço com Regras de Negócio
@router.post("/tasks/", response_model=task_schema.TaskInDB, status_code=201)
def create_task(
    task_in: task_schema.TaskCreate, 
    db: Session = Depends(get_db),
    service: TaskService = Depends(get_task_service)
):
    """Cria uma nova tarefa."""
    try:
        return service.create_task(db=db, task_in=task_in)
    except (TaskLogicError, NotFoundError) as e:
        # Erro de regra de negócio (400) ou não encontrado (404)
        status = 404 if isinstance(e, NotFoundError) else 400
        raise HTTPException(status_code=status, detail=e.detail)
    except Exception as e:
        logger.error(f"Erro inesperado ao criar tarefa: {e}")
        raise HTTPException(status_code=500, detail="Erro interno no servidor")


# CRUD 4: Update (Task)
@router.patch("/tasks/{task_id}", response_model=task_schema.TaskInDB)
def update_task(
    task_id: int, 
    task_in: task_schema.TaskUpdate, 
    db: Session = Depends(get_db)
):
    """Atualiza parcialmente uma tarefa."""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    
    update_data = task_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)
        
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

# CRUD 5: Delete (Task) - Usa o Serviço com Regras de Negócio
@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    service: TaskService = Depends(get_task_service)
):
    """Deleta uma tarefa."""
    try:
        service.delete_task(db=db, task_id=task_id)
    except (TaskLogicError, NotFoundError) as e:
        status = 404 if isinstance(e, NotFoundError) else 400
        raise HTTPException(status_code=status, detail=e.detail)
    # 204 No Content não deve retornar corpo
    # return {"ok": True} 
    

# --- 2 FUNCIONALIDADES DE CONSULTA/BUSCA (Filtros e Ordenação) ---

@router.get("/tasks/", response_model=list[task_schema.TaskInDB])
def list_tasks(
    status: TaskStatus | None = Query(None, description="Filtrar por status"),
    priority: TaskPriority | None = Query(None, description="Filtrar por prioridade"),
    sort_by: str | None = Query(None, description="Ordenar por: 'due_date_asc', 'due_date_desc', 'priority'"),
    db: Session = Depends(get_db),
    service: TaskService = Depends(get_task_service)
):
    """Lista tarefas com filtros e ordenação avançada."""
    return service.get_tasks_with_filters(db, status, priority, sort_by)


# --- MANIPULAÇÃO DE ARQUIVOS (Leitura/Escrita) ---

@router.get("/tasks/export/csv")
def export_tasks_csv(db: Session = Depends(get_db)):
    """Exporta todas as tarefas como um arquivo CSV."""
    tasks = db.query(Task).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Cabeçalho
    writer.writerow(["id", "title", "status", "priority", "due_date", "owner_id"])
    
    # Dados
    for task in tasks:
        writer.writerow([
            task.id, 
            task.title, 
            task.status.value, 
            task.priority.value, 
            task.due_date, 
            task.owner_id
        ])
    
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=tasks_export.csv"}
    )

@router.get("/tasks/{task_id}", response_model=task_schema.TaskInDB)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Busca uma tarefa única pelo ID."""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return db_task