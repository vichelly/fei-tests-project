import logging
from sqlalchemy.orm import Session
from sqlalchemy import func, asc, desc, case
from datetime import datetime, timezone
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate
from app.utils.exceptions import TaskLogicError, NotFoundError

# Obtém uma instância do logger
logger = logging.getLogger(__name__)

class TaskService:
    """Camada de Lógica de Negócio para Tarefas."""
    
    def __init__(self):
        # Em um app real, injetaríamos um repositório aqui
        # Para simplificar, vamos usar a sessão direto
        pass

    def create_task(self, db: Session, task_in: TaskCreate) -> Task:
        """Cria uma nova tarefa com validações de negócio."""
        
        # --- REGRA DE NEGÓCIO 1 (Validação com múltiplas condições) ---
        if task_in.due_date and task_in.due_date < datetime.now(timezone.utc):
            logger.warning(f"Tentativa de criar tarefa com data passada: {task_in.due_date}")
            raise TaskLogicError(detail="A data de vencimento não pode estar no passado.")

        # --- REGRA DE NEGÓCIO 2 (Interação entre entidades) ---
        pending_tasks_count = db.query(Task).filter(
            Task.owner_id == task_in.owner_id,
            Task.status == TaskStatus.PENDING
        ).count()
        
        if pending_tasks_count >= 10:
            logger.error(f"Usuário {task_in.owner_id} atingiu limite de tarefas pendentes.")
            raise TaskLogicError(detail="Usuário atingiu o limite de 10 tarefas pendentes.")

        # Verifica se o usuário (owner) existe
        user = db.query(User).filter(User.id == task_in.owner_id).first()
        if not user:
            raise NotFoundError(detail="Usuário (owner) não encontrado.")

        # Cria a tarefa (simulando um repositório)
        db_task = Task(**task_in.model_dump())
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        logger.info(f"Tarefa {db_task.id} criada para o usuário {db_task.owner_id}.")
        return db_task

    def delete_task(self, db: Session, task_id: int) -> None:
        """Deleta uma tarefa, se as regras permitirem."""
        db_task = db.query(Task).filter(Task.id == task_id).first()
        if not db_task:
            raise NotFoundError(detail="Tarefa não encontrada.")

        # --- REGRA DE NEGÓCIO 3 (Cálculo/Processamento) ---
        # "Regra": Tarefas de alta prioridade não podem ser deletadas.
        # Devem ser rebaixadas para 'medium' ou 'low' primeiro.
        if db_task.priority == TaskPriority.HIGH:
            logger.warning(f"Tentativa de deletar tarefa de alta prioridade: {task_id}")
            raise TaskLogicError(
                detail="Não é permitido deletar tarefas de alta prioridade. "
                       "Rebaixe a prioridade primeiro."
            )
        
        db.delete(db_task)
        db.commit()
        logger.info(f"Tarefa {task_id} deletada.")

    def get_tasks_with_filters(
        self, 
        db: Session, 
        status: TaskStatus | None, 
        priority: TaskPriority | None, 
        sort_by: str | None
    ) -> list[Task]:
        """
        Busca tarefas com filtros e ordenação.
        Cumpre o requisito: 2 funcionalidades de consulta/busca com filtros e ordenação
        """
        query = db.query(Task)
        
        if status:
            query = query.filter(Task.status == status)
        
        if priority:
            query = query.filter(Task.priority == priority)
            
        if sort_by:
            if sort_by == "due_date_asc":
                query = query.order_by(asc(Task.due_date))
            elif sort_by == "due_date_desc":
                query = query.order_by(desc(Task.due_date))
            elif sort_by == "priority":
                # Esta é a forma correta (SQL padrão) de ordenar por prioridade
                priority_order = case(
                    (Task.priority == TaskPriority.HIGH, 1),
                    (Task.priority == TaskPriority.MEDIUM, 2),
                    (Task.priority == TaskPriority.LOW, 3),
                    else_=4 # Garante que outros valores fiquem por último
                )
                query = query.order_by(priority_order)
        
        return query.all()
