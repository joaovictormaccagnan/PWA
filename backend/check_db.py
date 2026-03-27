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

print(f"Tentando conectar a: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SHOW TABLES;"))
        tables = result.fetchall()
        print(f"Tabelas no banco: {tables}")
        
        if not tables:
            print("\n⚠️ Banco vazio! Nenhuma tabela encontrada.")
        else:
            print(f"\n✓ Encontradas {len(tables)} tabelas")
            
except Exception as e:
    print(f"❌ Erro ao conectar: {e}")
