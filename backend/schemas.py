from pydantic import BaseModel
from typing import List, Optional


# ==================== PRODUTO ====================
class ProdutoBase(BaseModel):
    nome: str
    preco: float
    quantidade: int


class ProdutoCreate(ProdutoBase):
    pass


class Produto(ProdutoBase):
    id: int
    class Config:
        from_attributes = True


# ==================== CLIENTE ====================
class ClienteBase(BaseModel):
    nome: str
    telefone: str
    limite_fiado: float


class ClienteCreate(ClienteBase):
    pass


class Cliente(ClienteBase):
    id: int
    debito: float
    class Config:
        from_attributes = True


# ==================== VENDA ====================
class ItemVendaBase(BaseModel):
    produto_id: int
    quantidade: int
    preco_unitario: float


class VendaCreate(BaseModel):
    cliente_id: Optional[int] = None
    total: float
    itens: List[ItemVendaBase]


class Venda(BaseModel):
    id: int
    cliente_id: Optional[int]
    total: float
    class Config:
        from_attributes = True


# ==================== PAGAMENTO ====================
class PagamentoCreate(BaseModel):
    cliente_id: int
    valor: float
