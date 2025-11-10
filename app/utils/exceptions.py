class BusinessLogicError(Exception):
    """Exceção base para erros de regra de negócio."""
    def __init__(self, detail: str):
        self.detail = detail
        # Adiciona isso para que str(excecao) funcione
        super().__init__(detail) 

class NotFoundError(BusinessLogicError):
    """Lançado quando um recurso não é encontrado."""
    # Adiciona o init que passa o 'detail' para o pai
    def __init__(self, detail: str):
        super().__init__(detail)

class TaskLogicError(BusinessLogicError):
    """Lançado para regras específicas de tarefas."""
    # Adiciona o init que passa o 'detail' para o pai
    def __init__(self, detail: str):
        super().__init__(detail)