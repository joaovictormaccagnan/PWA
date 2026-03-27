import sys
sys.path.insert(0, 'c:/Users/aluno/Desktop/PWA_COMPLETA/backend')

from database import SessionLocal, engine
from main import db_models

try:
    db = SessionLocal()
    produtos = db.query(db_models.Produto).all()
    print(f"Produtos encontrados: {len(produtos)}")
    for p in produtos:
        print(f"  - {p.nome}: R$ {p.preco}")
    db.close()
except Exception as e:
    print(f"Erro: {e}")
    import traceback
    traceback.print_exc()
