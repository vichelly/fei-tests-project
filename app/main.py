import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.core.logging_conf import setup_logging
from app.api.v1 import endpoints
from app.utils.exceptions import BusinessLogicError, NotFoundError
from app.db.base import Base # Import Base
from app.db.session import engine # Import engine

# 1. Setup do Logging
setup_logging()
logger = logging.getLogger(__name__)

# Cria as tabelas no DB (simples, para produção use Alembic)
logger.info("Verificando e criando tabelas do banco de dados...")
Base.metadata.create_all(bind=engine)
logger.info("Tabelas prontas.")


app = FastAPI(
    title="API de Gerenciamento de Tarefas",
    description="Projeto de exemplo para demonstrar arquitetura e FastAPI.",
    version="1.0.0"
)

# 2. Tratamento de Exceções Personalizado
@app.exception_handler(BusinessLogicError)
async def business_logic_exception_handler(request: Request, exc: BusinessLogicError):
    """Captura exceções de regras de negócio e retorna 400."""
    logger.warning(f"Erro de regra de negócio: {exc.detail}")
    return JSONResponse(
        status_code=400,
        content={"message": f"Erro na operação: {exc.detail}"},
    )

@app.exception_handler(NotFoundError)
async def not_found_exception_handler(request: Request, exc: NotFoundError):
    """Captura exceções de 'não encontrado' e retorna 404."""
    logger.info(f"Recurso não encontrado: {exc.detail}")
    return JSONResponse(
        status_code=404,
        content={"message": f"Recurso não encontrado: {exc.detail}"},
    )

# 3. Inclusão dos Roteadores (Endpoints)
app.include_router(endpoints.router, prefix="/api/v1", tags=["v1"])

@app.get("/", tags=["Root"])
def read_root():
    """Endpoint raiz para verificar se a API está online."""
    return {"message": "Bem-vindo à API de Tarefas!"}
