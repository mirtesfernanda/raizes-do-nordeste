# Raízes do Nordeste — Back-end

API REST para rede de lanchonetes: pedidos multicanal, estoque por unidade, pagamento simulado, fidelidade e LGPD.

## Links Públicos
- **Repositório:** [https://github.com/mirtesfernanda/raizes-do-nordeste](https://github.com/mirtesfernanda/raizes-do-nordeste)
- **Swagger / OpenAPI (GitHub Pages):** [https://mirtesfernanda.github.io/raizes-do-nordeste/swagger/](https://mirtesfernanda.github.io/raizes-do-nordeste/swagger/)
- **Coleção Postman (.json):** [https://github.com/mirtesfernanda/raizes-do-nordeste/blob/main/postman/raizes.postman_collection.json](https://github.com/mirtesfernanda/raizes-do-nordeste/blob/main/postman/raizes.postman_collection.json)

## Executar localmente
Requisitos: Python 3.11+ e Docker.

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env && set -a && source .env && set +a
    docker compose up -d --wait
    alembic upgrade head
    pytest -v
    uvicorn raizes.api.main:app --app-dir src --port 8000

- **Swagger interativo local:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) (a raiz / redireciona automaticamente para /docs).

## Seed e Testes Postman (Newman)
Em outro terminal, na pasta do projeto e com o mesmo ambiente virtual ativado:

    source .venv/bin/activate
    set -a && source .env && set +a
    export SENHA_DEMO="SuaSenhaDemo123!"
    PYTHONPATH=src python scripts/semear.py
    npx newman@6 run postman/raizes.postman_collection.json -e postman/local.env.json

## Estrutura
- src/raizes/domain: regras de negócio
- src/raizes/application: casos de uso
- src/raizes/infrastructure: persistência e integrações
- src/raizes/api: rotas e contratos
- migrations, scripts, tests, postman, docs (inclui Swagger estático e diagramas/DER)
