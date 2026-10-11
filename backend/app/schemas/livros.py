from pydantic import BaseModel, Field
from typing import Optional

class LivroSchema(BaseModel):
    sku: str = Field(..., description="Identificador único do livro")
    titulo: str
    autor: str
    preco_centavos: int = Field(..., gt=0, description="Preço em centavos")
    estoque: int = Field(..., ge=0)
    disponivel: int = Field(..., ge=0)
    imagem_url: Optional[str] = None