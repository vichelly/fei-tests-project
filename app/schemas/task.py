from pydantic import BaseModel, constr, ConfigDict
from datetime import datetime, timezone
from app.models.task import TaskStatus, TaskPriority

class TaskBase(BaseModel):
    title: constr(min_length=3, max_length=100) # Regra de validação
    description: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None

class TaskCreate(TaskBase):
    owner_id: int

class TaskUpdate(BaseModel):
    title: constr(min_length=3, max_length=100) | None = None
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: datetime | None = None

class TaskInDB(TaskBase):
    id: int
    owner_id: int
    status: TaskStatus
    created_at: datetime
    class Config:
        from_attributes = True
    
class TaskInDB(TaskBase):
    id: int
    owner_id: int
    status: TaskStatus
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
