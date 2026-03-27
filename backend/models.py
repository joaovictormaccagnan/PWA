from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# Schemas para Produtos
class ProdutoBase(BaseModel):
    nome: str
    preco: float
    quantidade: int = 0


class ProdutoCreate(ProdutoBase):
    pass


class Produto(ProdutoBase):
    id: int
    data_cadastro: datetime
   
    class Config:
        from_attributes = True


# Schemas para Clientes
class ClienteBase(BaseModel):
    nome: str
    telefone: Optional[str] = None
    limite_fiado: float = 0


class ClienteCreate(ClienteBase):
    pass


class Cliente(ClienteBase):
    id: int
    debito: float = 0
    data_cadastro: datetime
   
    class Config:
        from_attributes = True


# Schemas para Itens de Venda
class ItemVendaBase(BaseModel):
    produto_id: int
    quantidade: int
    preco_unitario: float


class ItemVendaCreate(ItemVendaBase):
    pass


class ItemVenda(ItemVendaBase):
    id: int
    venda_id: int
   
    class Config:
        from_attributes = True


# Schemas para Vendas
class VendaBase(BaseModel):
    cliente_id: Optional[int] = None
    total: float


class VendaCreate(VendaBase):
    itens: List[ItemVendaCreate]


class Venda(VendaBase):
    id: int
    data: datetime
    itens: List[ItemVenda] = []
   
    class Config:
        from_attributes = True


# Schemas para Pagamentos
class PagamentoCreate(BaseModel):
    cliente_id: int
    valor: float
