import requests
import json

# Testar endpoints
try:
    # Produtos
    resp = requests.get('http://127.0.0.1:8000/api/produtos')
    print(f"Status Produtos: {resp.status_code}")
    print(f"Content: {resp.text}")
    
except Exception as e:
    print(f"Erro: {e}")
