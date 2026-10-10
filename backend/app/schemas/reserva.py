from pydantic import BaseModel, Field
from typing import List

class ItemReservaSchema(BaseModel):
    sku: str
    quantidade: int = Field(..., gt=0, le=3, description="Máximo 3 unidades por SKU")

class CriarReservaSchema(BaseModel):
    cliente_id: str
    itens: List[ItemReservaSchema] = Field(..., min_length=1)