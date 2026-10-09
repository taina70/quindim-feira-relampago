from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class LivroSchema(BaseModel):
    sku: str = Field(..., description="Identificador único do livro")
    titulo: str
    autor: str
    preco: float = Field(..., gt=0)
    estoque: int = Field(..., ge=0)
    imagem_url: Optional[str] = None

class CriarReservaSchema(BaseModel):
    livro_sku: str
    quantidade: int = Field(1, gt=0)
    usuario_id: str

class ReservaResponseSchema(BaseModel):
    id: str
    livro_sku: str
    quantidade: int
    usuario_id: str
    status: str  # "ativa", "expirada", "concluida"
    criado_em: datetime

class FinalizarReservaSchema(BaseModel):
    reserva_id: str = Field(..., description="ID da reserva a ser finalizada")
    usuario_id: str = Field(..., description="ID do usuário dono da reserva")

