from pydantic import BaseModel, Field, model_validator
from typing import List

class ItemReservaSchema(BaseModel):
    sku: str
    quantidade: int = Field(..., gt=0, le=3, description="Máximo 3 unidades por SKU")

class CriarReservaSchema(BaseModel):
    cliente_id: str
    itens: List[ItemReservaSchema] = Field(..., min_length=1)

    @model_validator(mode="after")
    def validar_limite_total_por_sku(self):
            totais_por_sku = {}
            for item in self.itens:
                totais_por_sku[item.sku] = totais_por_sku.get(item.sku, 0) + item.quantidade
                if totais_por_sku[item.sku] > 3:
                    raise ValueError(f"O limite máximo é de 3 unidades por SKU. O SKU '{item.sku}' possui {totais_por_sku[item.sku]} unidades no total.")
            return self
