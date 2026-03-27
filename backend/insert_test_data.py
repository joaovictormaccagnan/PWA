import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "banco")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

print("Verificando dados nas tabelas...")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        # Verificar produtos
        result = conn.execute(text("SELECT COUNT(*) FROM produtos"))
        count = result.scalar()
        print(f"Produtos: {count}")
        
        # Verificar clientes
        result = conn.execute(text("SELECT COUNT(*) FROM clientes"))
        count = result.scalar()
        print(f"Clientes: {count}")
        
        # Inserir um produto de teste
        print("\nInserindo produto de teste...")
        conn.execute(text(
            "INSERT INTO produtos (nome, preco, quantidade) VALUES ('Arroz 5kg', 25.90, 10)"
        ))
        conn.commit()
        print("✓ Produto inserido")
        
        # Verificar novamente
        result = conn.execute(text("SELECT COUNT(*) FROM produtos"))
        count = result.scalar()
        print(f"Produtos agora: {count}")
        
except Exception as e:
    print(f"❌ Erro: {e}")
    import traceback
    traceback.print_exc()
