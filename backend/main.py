from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from datetime import datetime, timedelta

from database import engine, get_db, init_db, Produto, Cliente, Venda, ItemVenda
import schemas

# Criar tabelas
init_db()

app = FastAPI(title="Mercearia do João API", version="1.0.0")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@app.get("/")
def root():
    return {
        "mensagem": "Bem-vindo à API da Mercearia do João",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/api/produtos",
            "clientes": "/api/clientes",
            "vendas": "/api/vendas",
            "pagamentos": "/api/pagamentos",
            "relatorios": "/api/relatorios",
            "docs": "/docs"
        }
    }

# ==================== ENDPOINTS PRODUTOS ====================
@app.get("/api/produtos", response_model=List[schemas.Produto])
def get_produtos(db: Session = Depends(get_db)):
    """Lista todos os produtos"""
    stmt = select(Produto)
    produtos = db.execute(stmt).scalars().all()
    return produtos

@app.post("/api/produtos", response_model=schemas.Produto)
def create_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    """Cria um novo produto"""
    db_produto = Produto(
        nome=produto.nome,
        preco=produto.preco,
        quantidade=produto.quantidade
    )
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto

@app.put("/api/produtos/{produto_id}", response_model=schemas.Produto)
def update_produto(produto_id: int, produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    """Atualiza um produto"""
    stmt = select(Produto).where(Produto.id == produto_id)
    db_produto = db.execute(stmt).scalars().first()
    if not db_produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    db_produto.nome = produto.nome
    db_produto.preco = produto.preco
    db_produto.quantidade = produto.quantidade
    
    db.commit()
    db.refresh(db_produto)
    return db_produto

@app.delete("/api/produtos/{produto_id}")
def delete_produto(produto_id: int, db: Session = Depends(get_db)):
    """Remove um produto"""
    stmt = select(Produto).where(Produto.id == produto_id)
    db_produto = db.execute(stmt).scalars().first()
    if not db_produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    db.delete(db_produto)
    db.commit()
    return {"message": "Produto removido com sucesso"}

# ==================== ENDPOINTS CLIENTES ====================
@app.get("/api/clientes", response_model=List[schemas.Cliente])
def get_clientes(db: Session = Depends(get_db)):
    """Lista todos os clientes"""
    stmt = select(Cliente)
    clientes = db.execute(stmt).scalars().all()
    return clientes

@app.post("/api/clientes", response_model=schemas.Cliente)
def create_cliente(cliente: schemas.ClienteCreate, db: Session = Depends(get_db)):
    """Cria um novo cliente"""
    db_cliente = Cliente(
        nome=cliente.nome,
        telefone=cliente.telefone,
        limite_fiado=cliente.limite_fiado
    )
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    return db_cliente

@app.get("/api/clientes/{cliente_id}", response_model=schemas.Cliente)
def get_cliente(cliente_id: int, db: Session = Depends(get_db)):
    """Retorna informações de um cliente"""
    stmt = select(Cliente).where(Cliente.id == cliente_id)
    cliente = db.execute(stmt).scalars().first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return cliente

# ==================== ENDPOINTS VENDAS ====================
@app.post("/api/vendas", response_model=schemas.Venda)
def create_venda(venda: schemas.VendaCreate, db: Session = Depends(get_db)):
    """Registra uma nova venda"""
    
    # Verificar estoque e cliente
    for item in venda.itens:
        produto = db.query(Produto).filter(Produto.id == item.produto_id).first()
        if not produto:
            raise HTTPException(status_code=404, detail=f"Produto {item.produto_id} não encontrado")
        if produto.quantidade < item.quantidade:
            raise HTTPException(status_code=400, detail=f"Estoque insuficiente para {produto.nome}")
    
    # Verificar limite de fiado
    if venda.cliente_id:
        cliente = db.query(Cliente).filter(Cliente.id == venda.cliente_id).first()
        if cliente and (cliente.debito + venda.total) > cliente.limite_fiado:
            raise HTTPException(status_code=400, detail="Cliente excedeu o limite de fiado")
    
    # Criar venda
    db_venda = Venda(
        cliente_id=venda.cliente_id,
        total=venda.total
    )
    db.add(db_venda)
    db.flush()
    
    # Criar itens e atualizar estoque
    for item in venda.itens:
        db_item = ItemVenda(
            venda_id=db_venda.id,
            produto_id=item.produto_id,
            quantidade=item.quantidade,
            preco_unitario=item.preco_unitario
        )
        db.add(db_item)
        
        # Atualizar estoque
        produto = db.query(Produto).filter(Produto.id == item.produto_id).first()
        produto.quantidade -= item.quantidade
    
    # Atualizar débito do cliente
    if venda.cliente_id:
        cliente = db.query(Cliente).filter(Cliente.id == venda.cliente_id).first()
        if cliente:
            cliente.debito += venda.total
    
    db.commit()
    db.refresh(db_venda)
    return db_venda

@app.get("/api/vendas", response_model=List[schemas.Venda])
def get_vendas(
    inicio: str = None,
    fim: str = None,
    db: Session = Depends(get_db)
):
    """Lista vendas com filtro de data"""
    query = db.query(Venda)
    
    if inicio:
        query = query.filter(Venda.data >= datetime.fromisoformat(inicio))
    if fim:
        query = query.filter(Venda.data <= datetime.fromisoformat(fim))
    
    vendas = query.order_by(Venda.data.desc()).all()
    return vendas

# ==================== ENDPOINTS PAGAMENTOS ====================
@app.post("/api/pagamentos")
def registrar_pagamento(pagamento: schemas.PagamentoCreate, db: Session = Depends(get_db)):
    """Registra um pagamento de fiado"""
    stmt = select(Cliente).where(Cliente.id == pagamento.cliente_id)
    cliente = db.execute(stmt).scalars().first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    
    if pagamento.valor > cliente.debito:
        raise HTTPException(status_code=400, detail="Valor maior que o débito")
    
    cliente.debito -= pagamento.valor
    db.commit()
    
    return {"message": "Pagamento registrado com sucesso", "novo_debito": cliente.debito}

# ==================== ENDPOINTS RELATÓRIOS ====================
@app.get("/api/relatorios/vendas")
def get_relatorio_vendas(
    periodo: str = "dia",
    db: Session = Depends(get_db)
):
    """Gera relatório de vendas"""
    try:
        agora = datetime.now()
        
        if periodo == "dia":
            inicio = agora.replace(hour=0, minute=0, second=0, microsecond=0)
        elif periodo == "semana":
            inicio = agora - timedelta(days=7)
        elif periodo == "mes":
            inicio = agora - timedelta(days=30)
        else:
            inicio = agora.replace(hour=0, minute=0, second=0, microsecond=0)
        
        vendas = db.execute(select(Venda)).scalars().all()
        vendas_filtradas = [v for v in vendas if v.data and v.data >= inicio]
        total = sum(v.total for v in vendas_filtradas)
        
        return {
            "periodo": periodo,
            "total_vendas": len(vendas_filtradas),
            "valor_total": total,
            "data_inicio": inicio.isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/relatorios/clientes")
def get_relatorio_clientes(db: Session = Depends(get_db)):
    """Gera relatório de clientes com débitos"""
    stmt = select(Cliente)
    clientes = db.execute(stmt).scalars().all()
    
    return {
        "total_clientes": len(clientes),
        "total_debitos": sum(c.debito for c in clientes),
        "clientes_com_debito": [
            {"id": c.id, "nome": c.nome, "debito": c.debito}
            for c in clientes if c.debito > 0
        ]
    }

