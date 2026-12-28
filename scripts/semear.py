"""Cria dados de demonstração. Uso: SENHA_DEMO=... python scripts/semear.py"""
import json
import os
import uuid
from pathlib import Path

from raizes.infrastructure.repositorio import Repo, engine
from raizes.infrastructure.servicos import gerar_hash


def semear(senha: str) -> dict:
    marca = uuid.uuid4().hex[:8]
    with engine.begin() as c:
        repo = Repo(c)
        unidade = repo.um("""INSERT INTO unidade (nome, regiao, cozinha_completa)
            VALUES ('Recife','Nordeste',true) RETURNING id""")["id"]
        produto = repo.um("INSERT INTO produto (nome) VALUES ('Cuscuz recheado') RETURNING id")["id"]
        repo.q("INSERT INTO cardapio_item (unidade_id, produto_id, preco_centavos) VALUES (:u,:p,1500)",
               u=unidade, p=produto)
        repo.q("INSERT INTO estoque VALUES (:u,:p,10)", u=unidade, p=produto)
        emails = {}
        for perfil in ("CLIENTE", "ATENDENTE", "COZINHA", "GERENTE", "MATRIZ"):
            emails[perfil] = f"{perfil.lower()}-{marca}@exemplo.com"
            repo.q("""INSERT INTO usuario (nome, email, senha_hash, perfil, unidade_id)
                VALUES (:n,:e,:s,:n,:u)""", n=perfil, e=emails[perfil], s=gerar_hash(senha),
                   u=None if perfil in ("CLIENTE", "MATRIZ") else unidade)
    return {"unidade": unidade, "produto": produto, "emails": emails}


if __name__ == "__main__":
    d = semear(os.environ["SENHA_DEMO"])
    valores = {"senha": os.environ["SENHA_DEMO"], "unidade": d["unidade"], "produto": d["produto"]}
    valores |= {f"email{k.title()}": v for k, v in d["emails"].items()}
    Path("postman/local.env.json").write_text(json.dumps(
        {"name": "local", "values": [{"key": k, "value": str(v)} for k, v in valores.items()]}))
    print(d)
