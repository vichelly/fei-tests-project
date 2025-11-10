from pydantic import BaseModel, EmailStr, ConfigDict

class UserBase(BaseModel):
    username: str
    email: EmailStr  # Validação de email já inclusa

class UserCreate(UserBase):
    """
    Este é o schema que o endpoint de criação usa.
    Ele estava faltando.
    """
    pass

class UserInDB(UserBase):
    """Este é o schema para retornar dados do banco."""
    id: int
    model_config = ConfigDict(from_attributes=True) # Correção do Pydantic