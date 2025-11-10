from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Type, Any
from sqlalchemy.orm import Session
from app.db.base import Base

# Tipos genéricos
ModelType = TypeVar("ModelType", bound=Base)
SchemaType = TypeVar("SchemaType")

class AbstractRepository(ABC, Generic[ModelType]):
    """Interface (Classe Abstrata) para o Repositório."""
    
    @abstractmethod
    def get(self, db: Session, id: Any) -> ModelType | None:
        """Busca um item pelo ID."""
        raise NotImplementedError

    @abstractmethod
    def create(self, db: Session, obj_in: SchemaType) -> ModelType:
        """Cria um novo item."""
        raise NotImplementedError

    @abstractmethod
    def update(self, db: Session, db_obj: ModelType, obj_in: SchemaType) -> ModelType:
        """Atualiza um item."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, db: Session, db_obj: ModelType) -> None:
        """Deleta um item."""
        raise NotImplementedError

# --- Implementação Concreta ---

class SQLAlchemyRepository(AbstractRepository[ModelType]):
    """Implementação concreta do repositório para SQLAlchemy."""
    
    def __init__(self, model: Type[ModelType]):
        """
        Args:
            model: O modelo SQLAlchemy (ex: models.Task.Task)
        """
        self.model = model

    def get(self, db: Session, id: Any) -> ModelType | None:
        """Busca um item pelo ID."""
        return db.query(self.model).filter(self.model.id == id).first()

    def create(self, db: Session, obj_in: SchemaType) -> ModelType:
        """Cria um novo item."""
        db_obj = self.model(**obj_in.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(self, db: Session, db_obj: ModelType, obj_in: SchemaType) -> ModelType:
        """Atualiza um item."""
        obj_data = obj_in.model_dump(exclude_unset=True)
        for field, value in obj_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, db_obj: ModelType) -> None:
        """Deleta um item."""
        db.delete(db_obj)
        db.commit()
