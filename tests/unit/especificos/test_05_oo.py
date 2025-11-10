import pytest
from app.db.repository import AbstractRepository, SQLAlchemyRepository
from app.models.task import Task
import inspect

def test_repository_inheritance():
    """
    ▶ CENÁRIO 1: Testar herança e interface.
    Garante que nossa implementação concreta herda da interface abstrata.
    """
    # issubclass() verifica a herança
    assert issubclass(SQLAlchemyRepository, AbstractRepository)

def test_repository_implements_all_abstract_methods():
    """
    ▶ CENÁRIO 2: Testar métodos abstratos.
    Garante que a classe concreta implementou TODOS os métodos
    marcados como @abstractmethod na classe pai.
    """
    # Pega todos os métodos abstratos da interface
    abstract_methods = {
        name for name, func in inspect.getmembers(AbstractRepository) 
        if getattr(func, "__isabstractmethod__", False)
    }
    
    # Pega todos os métodos implementados na classe concreta
    implemented_methods = set(vars(SQLAlchemyRepository))
    
    # Verifica se a classe concreta implementou todos
    assert abstract_methods.issubset(implemented_methods)
    assert "create" in abstract_methods
    assert "get" in abstract_methods

def test_repository_instantiation():
    """
    ▶ CENÁRIO 3: Testar a instanciação da classe concreta.
    """
    # A classe concreta precisa de um modelo (ex: Task) para ser instanciada
    repo = SQLAlchemyRepository(model=Task)
    assert isinstance(repo, SQLAlchemyRepository)
    assert isinstance(repo, AbstractRepository) # Prova de polimorfismo