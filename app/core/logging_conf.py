import logging
from app.core.config import settings

def setup_logging():
    """Configura o sistema de logging."""
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler()  # Envia logs para o console
            # Poderia adicionar FileHandler aqui
        ]
    )
    logger = logging.getLogger(__name__)
    logger.info("Logging configurado com sucesso.")
